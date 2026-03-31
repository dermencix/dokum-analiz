from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.core.calculation_service import CalculationService, ElementCalculationResult
from app.core.element_service import ElementService
from app.core.matching_service import MatchingService
from app.core.models import Element, Recipe
from app.core.recipe_service import RecipeService
from app.core.validation_service import ValidationService
from app.ocr.spectrometer_adapter import adapt_ocr_values_to_core


class AnalysisPage(QWidget):
    def __init__(
        self,
        element_service: ElementService,
        recipe_service: RecipeService,
        matching_service: MatchingService,
        calculation_service: CalculationService,
        validation_service: ValidationService,
    ) -> None:
        super().__init__()
        self._element_service = element_service
        self._recipe_service = recipe_service
        self._matching_service = matching_service
        self._calculation_service = calculation_service
        self._validation_service = validation_service

        self._active_elements: list[Element] = element_service.get_active_elements()
        self._recipes: list[Recipe] = recipe_service.get_all_recipes()
        self._element_inputs: dict[str, QDoubleSpinBox] = {}

        self._build_ui()

    def _build_ui(self) -> None:
        main_layout = QHBoxLayout(self)

        # --- Left: form ---
        form_group = QGroupBox("Giriş")
        form_layout = QFormLayout(form_group)

        self._analysis_code_input = QLineEdit()
        self._analysis_code_input.setPlaceholderText("Örn: 40, GGG 45-03")
        form_layout.addRow("Analiz Kodu:", self._analysis_code_input)

        self._recipe_combo = QComboBox()
        self._recipe_combo.addItem("-- Seçiniz --", None)
        for recipe in self._recipes:
            self._recipe_combo.addItem(recipe.display_name, recipe.code)
        form_layout.addRow("Reçete:", self._recipe_combo)

        self._total_weight_input = QDoubleSpinBox()
        self._total_weight_input.setRange(0.0, 99999.0)
        self._total_weight_input.setDecimals(1)
        self._total_weight_input.setSuffix(" kg")
        self._total_weight_input.setValue(1000.0)
        form_layout.addRow("Toplam Sıvı Metal:", self._total_weight_input)

        for element in self._active_elements:
            spin = QDoubleSpinBox()
            spin.setRange(0.0, 100.0)
            spin.setDecimals(3)
            spin.setSuffix(" %")
            self._element_inputs[element.key] = spin
            form_layout.addRow(f"{element.key} ({element.display_name}):", spin)

        btn_layout = QHBoxLayout()
        ocr_btn = QPushButton("OCR Demo Yükle")
        ocr_btn.clicked.connect(self._on_ocr_demo)
        calc_btn = QPushButton("Hesapla")
        calc_btn.clicked.connect(self._on_calculate)
        btn_layout.addWidget(ocr_btn)
        btn_layout.addWidget(calc_btn)
        form_layout.addRow(btn_layout)

        self._status_label = QLabel("")
        self._status_label.setWordWrap(True)
        form_layout.addRow(self._status_label)

        main_layout.addWidget(form_group, stretch=1)

        # --- Right: results table ---
        result_group = QGroupBox("Sonuçlar")
        result_layout = QVBoxLayout(result_group)

        self._result_table = QTableWidget(0, 5)
        self._result_table.setHorizontalHeaderLabels(
            ["Element", "Mevcut %", "Hedef %", "Eklenecek (kg)", "Durum"]
        )
        self._result_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self._result_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        result_layout.addWidget(self._result_table)

        self._summary_label = QLabel("")
        result_layout.addWidget(self._summary_label)

        main_layout.addWidget(result_group, stretch=1)

    def _on_ocr_demo(self) -> None:
        example_ocr_fields = {
            "si_avg": "2,61",
            "mn_avg": "0,126",
            "cr_avg": "0,008",
            "cu_avg": "0,151",
            "analysis_code": "4GGG 45-03 POTA",
            "sn_avg": "0,010",
        }

        payload = adapt_ocr_values_to_core(example_ocr_fields)

        if payload.analysis_code:
            self._analysis_code_input.setText(payload.analysis_code)

        for key, value in payload.elements.items():
            if key in self._element_inputs and value is not None:
                self._element_inputs[key].setValue(value)

        if payload.analysis_code:
            matched = self._matching_service.match_recipe_by_analysis_code(
                payload.analysis_code
            )
            if matched:
                idx = self._recipe_combo.findData(matched.code)
                if idx >= 0:
                    self._recipe_combo.setCurrentIndex(idx)
                self._set_status(f"Reçete eşleşti: {matched.display_name}", ok=True)
            else:
                self._set_status("Eşleşen reçete bulunamadı. Lütfen manuel seçin.", ok=False)
        else:
            self._set_status("OCR demo verisi yüklendi.", ok=True)

    def _on_calculate(self) -> None:
        total_weight = self._total_weight_input.value()

        recipe_code = self._recipe_combo.currentData()
        if recipe_code is None:
            self._set_status("Lütfen bir reçete seçin.", ok=False)
            return

        recipe = self._recipe_service.get_recipe_by_code(recipe_code)
        if recipe is None:
            self._set_status("Seçilen reçete bulunamadı.", ok=False)
            return

        current_values: dict[str, float] = {}
        for key, spin in self._element_inputs.items():
            current_values[key] = spin.value()

        errors = self._validation_service.validate_for_calculation(
            total_weight, current_values
        )
        if errors:
            self._set_status("\n".join(errors), ok=False)
            return

        results = self._calculation_service.calculate_for_recipe(
            recipe=recipe,
            current_values=current_values,
            total_weight_kg=total_weight,
        )

        self._show_results(results)
        total_addition = sum(r.required_addition_kg for r in results)
        needs_action = sum(1 for r in results if r.status == "addition_required")
        self._summary_label.setText(
            f"Toplam ilave: {total_addition:.2f} kg  |  "
            f"Müdahale gereken: {needs_action} element"
        )
        self._set_status(f"Hesaplama tamamlandı. Reçete: {recipe.display_name}", ok=True)

    def _show_results(self, results: list[ElementCalculationResult]) -> None:
        self._result_table.setRowCount(len(results))
        for row, r in enumerate(results):
            self._result_table.setItem(row, 0, QTableWidgetItem(r.element_key))
            self._result_table.setItem(row, 1, QTableWidgetItem(f"{r.current_value:.3f}"))
            self._result_table.setItem(row, 2, QTableWidgetItem(f"{r.target_value:.3f}"))
            self._result_table.setItem(row, 3, QTableWidgetItem(f"{r.required_addition_kg:.2f}"))

            status_text = "Tamam" if r.status == "ok" else "İlave Gerekli"
            item = QTableWidgetItem(status_text)
            if r.status == "addition_required":
                item.setForeground(Qt.GlobalColor.red)
            else:
                item.setForeground(Qt.GlobalColor.darkGreen)
            self._result_table.setItem(row, 4, item)

    def _set_status(self, message: str, *, ok: bool) -> None:
        color = "green" if ok else "red"
        self._status_label.setText(f'<span style="color:{color}">{message}</span>')

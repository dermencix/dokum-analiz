from __future__ import annotations

from PySide6.QtCore import QEvent, QTimer, Signal, Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.core.models import Element, Recipe
from app.storage.config_saver import ConfigSaverError, save_elements, save_recipes


class SettingsPage(QWidget):
    settings_saved = Signal()

    def __init__(
        self,
        elements: list[Element],
        recipes: list[Recipe],
    ) -> None:
        super().__init__()
        self._elements = list(elements)
        self._recipes = list(recipes)
        self._current_recipe_idx: int = -1
        self._target_spin_order: list[QDoubleSpinBox] = []

        self._build_ui()
        self._load_elements_to_table()
        self._load_recipes_to_combo()

    # ------------------------------------------------------------------ build
    def _build_ui(self) -> None:
        main_layout = QHBoxLayout(self)

        # --- Left: elements ---
        elem_group = QGroupBox("Element Ayarları")
        elem_layout = QVBoxLayout(elem_group)

        self._elem_table = QTableWidget(0, 3)
        self._elem_table.setHorizontalHeaderLabels(["Element", "Aktif", "Saflık %"])
        self._elem_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        elem_layout.addWidget(self._elem_table)

        elem_save_btn = QPushButton("Elementleri Kaydet")
        elem_save_btn.clicked.connect(self._on_save_elements)
        elem_layout.addWidget(elem_save_btn)

        self._elem_status = QLabel("")
        self._elem_status.setWordWrap(True)
        elem_layout.addWidget(self._elem_status)

        main_layout.addWidget(elem_group, stretch=1)

        # --- Right: recipes ---
        recipe_group = QGroupBox("Reçete Ayarları")
        recipe_layout = QVBoxLayout(recipe_group)

        # recipe selector row
        selector_row = QHBoxLayout()
        self._recipe_combo = QComboBox()
        self._recipe_combo.currentIndexChanged.connect(self._on_recipe_selected)
        selector_row.addWidget(self._recipe_combo, stretch=1)

        add_btn = QPushButton("Yeni")
        add_btn.clicked.connect(self._on_add_recipe)
        delete_btn = QPushButton("Sil")
        delete_btn.clicked.connect(self._on_delete_recipe)
        selector_row.addWidget(add_btn)
        selector_row.addWidget(delete_btn)
        recipe_layout.addLayout(selector_row)

        # recipe code
        code_row = QHBoxLayout()
        code_row.addWidget(QLabel("Kod:"))
        self._recipe_code_input = QLineEdit()
        code_row.addWidget(self._recipe_code_input)
        recipe_layout.addLayout(code_row)

        # targets table
        recipe_layout.addWidget(QLabel("Hedef Değerler (aktif elementler):"))
        self._targets_table = QTableWidget(0, 2)
        self._targets_table.setHorizontalHeaderLabels(["Element", "Hedef %"])
        self._targets_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        recipe_layout.addWidget(self._targets_table)

        recipe_save_btn = QPushButton("Reçeteleri Kaydet")
        recipe_save_btn.clicked.connect(self._on_save_recipes)
        recipe_layout.addWidget(recipe_save_btn)

        self._recipe_status = QLabel("")
        self._recipe_status.setWordWrap(True)
        recipe_layout.addWidget(self._recipe_status)

        main_layout.addWidget(recipe_group, stretch=1)

    # ------------------------------------------------------------- eventFilter
    def eventFilter(self, obj: QWidget, event: QEvent) -> bool:
        if obj in self._target_spin_order:
            if (
                event.type() == QEvent.Type.KeyPress
                and isinstance(event, QKeyEvent)
                and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
            ):
                idx = self._target_spin_order.index(obj)
                if idx + 1 < len(self._target_spin_order):
                    self._target_spin_order[idx + 1].setFocus()
                    self._target_spin_order[idx + 1].selectAll()
                return True

            if event.type() == QEvent.Type.FocusIn:
                QTimer.singleShot(0, obj.selectAll)

        return super().eventFilter(obj, event)

    # --------------------------------------------------------------- elements
    def _load_elements_to_table(self) -> None:
        self._elem_table.setRowCount(len(self._elements))
        for row, elem in enumerate(self._elements):
            name_item = QTableWidgetItem(f"{elem.key} ({elem.display_name})")
            name_item.setFlags(name_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self._elem_table.setItem(row, 0, name_item)

            chk = QCheckBox()
            chk.setChecked(elem.active)
            chk_widget = QWidget()
            chk_layout = QHBoxLayout(chk_widget)
            chk_layout.addWidget(chk)
            chk_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            chk_layout.setContentsMargins(0, 0, 0, 0)
            self._elem_table.setCellWidget(row, 1, chk_widget)

            spin = QDoubleSpinBox()
            spin.setRange(0.1, 100.0)
            spin.setDecimals(1)
            spin.setSuffix(" %")
            spin.setValue(elem.purity)
            self._elem_table.setCellWidget(row, 2, spin)

    def _read_elements_from_table(self) -> list[Element]:
        updated: list[Element] = []
        for row, elem in enumerate(self._elements):
            chk_widget = self._elem_table.cellWidget(row, 1)
            chk = chk_widget.findChild(QCheckBox)
            spin: QDoubleSpinBox = self._elem_table.cellWidget(row, 2)

            updated.append(
                Element(
                    key=elem.key,
                    display_name=elem.display_name,
                    active=chk.isChecked(),
                    purity=spin.value(),
                    aliases=list(elem.aliases),
                    unit=elem.unit,
                )
            )
        return updated

    def _on_save_elements(self) -> None:
        try:
            updated = self._read_elements_from_table()
            save_elements(updated)
            self._elements = updated
            self._set_status(self._elem_status, "Elementler kaydedildi.", ok=True)
            # aktif elementler degismis olabilir, mevcut receteyi yeniden yukle
            self._save_current_recipe_to_list()
            self._show_recipe(self._current_recipe_idx)
            self.settings_saved.emit()
        except ConfigSaverError as exc:
            self._set_status(self._elem_status, str(exc), ok=False)

    # ---------------------------------------------------------------- recipes
    def _load_recipes_to_combo(self) -> None:
        self._recipe_combo.blockSignals(True)
        self._recipe_combo.clear()
        for recipe in self._recipes:
            self._recipe_combo.addItem(recipe.display_name, recipe.code)
        self._recipe_combo.blockSignals(False)

        if self._recipes:
            self._current_recipe_idx = 0
            self._recipe_combo.setCurrentIndex(0)
            self._show_recipe(0)
        else:
            self._current_recipe_idx = -1
            self._clear_recipe_detail()

    def _on_recipe_selected(self, new_index: int) -> None:
        if new_index < 0 or new_index >= len(self._recipes):
            return

        # once eski recetenin form verisini listeye kaydet
        self._save_current_recipe_to_list()

        # sonra yeni receteyi goster
        self._current_recipe_idx = new_index
        self._show_recipe(new_index)

    def _show_recipe(self, index: int) -> None:
        if index < 0 or index >= len(self._recipes):
            self._clear_recipe_detail()
            return

        recipe = self._recipes[index]
        self._recipe_code_input.setText(recipe.code)

        active_elements = [e for e in self._elements if e.active]
        self._targets_table.setRowCount(len(active_elements))
        self._target_spin_order = []

        for row, elem in enumerate(active_elements):
            name_item = QTableWidgetItem(elem.key)
            name_item.setFlags(name_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self._targets_table.setItem(row, 0, name_item)

            spin = QDoubleSpinBox()
            if elem.key == "Fe":
                spin.setRange(0.0, 999999.0)
                spin.setDecimals(0)
                spin.setSingleStep(1)
            else:
                spin.setRange(0.0, 100.0)
                spin.setDecimals(3)
                spin.setSingleStep(0.001)
                spin.setSuffix(" %")
            spin.setValue(recipe.targets.get(elem.key, 0.0))
            spin.installEventFilter(self)
            self._targets_table.setCellWidget(row, 1, spin)
            self._target_spin_order.append(spin)

    def _clear_recipe_detail(self) -> None:
        self._recipe_code_input.clear()
        self._targets_table.setRowCount(0)

    def _save_current_recipe_to_list(self) -> None:
        """Formdaki veriyi _current_recipe_idx'teki recipe nesnesine yazar."""
        idx = self._current_recipe_idx
        if idx < 0 or idx >= len(self._recipes):
            return

        code = self._recipe_code_input.text().strip()
        if not code:
            return

        targets: dict[str, float] = {}
        for row in range(self._targets_table.rowCount()):
            key_item = self._targets_table.item(row, 0)
            spin: QDoubleSpinBox = self._targets_table.cellWidget(row, 1)
            if key_item and spin:
                targets[key_item.text()] = spin.value()

        old = self._recipes[idx]
        self._recipes[idx] = Recipe(
            code=code,
            display_name=code,
            aliases=list(old.aliases),
            targets=targets,
        )

    def _on_add_recipe(self) -> None:
        code, ok = QInputDialog.getText(self, "Yeni Reçete", "Reçete kodu:")
        if not ok or not code.strip():
            return

        code = code.strip()
        self._save_current_recipe_to_list()

        active_targets = {e.key: 0.0 for e in self._elements if e.active}
        new_recipe = Recipe(
            code=code,
            display_name=code,
            aliases=[code],
            targets=active_targets,
        )
        self._recipes.append(new_recipe)
        self._load_recipes_to_combo()
        self._recipe_combo.setCurrentIndex(len(self._recipes) - 1)

    def _on_delete_recipe(self) -> None:
        idx = self._recipe_combo.currentIndex()
        if idx < 0 or idx >= len(self._recipes):
            return

        recipe = self._recipes[idx]
        reply = QMessageBox.question(
            self,
            "Reçete Sil",
            f'"{recipe.display_name}" reçetesini silmek istediğinize emin misiniz?',
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        self._current_recipe_idx = -1
        self._recipes.pop(idx)
        self._load_recipes_to_combo()

    def _on_save_recipes(self) -> None:
        try:
            self._save_current_recipe_to_list()
            save_recipes(self._recipes)
            self._load_recipes_to_combo()
            self._set_status(self._recipe_status, "Reçeteler kaydedildi.", ok=True)
            self.settings_saved.emit()
        except ConfigSaverError as exc:
            self._set_status(self._recipe_status, str(exc), ok=False)

    # ----------------------------------------------------------------- common
    @staticmethod
    def _set_status(label: QLabel, message: str, *, ok: bool) -> None:
        color = "green" if ok else "red"
        label.setText(f'<span style="color:{color}">{message}</span>')

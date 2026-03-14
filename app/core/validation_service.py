from __future__ import annotations

from collections.abc import Mapping

from app.core.element_service import ElementService
from app.core.models import Element


class ValidationService:
    def __init__(self, element_service: ElementService | None = None) -> None:
        self._element_service = element_service or ElementService()

    def validate_for_calculation(
        self,
        total_weight_kg: float,
        current_values: Mapping[str, float | None],
    ) -> list[str]:
        errors: list[str] = []
        errors.extend(self.validate_total_weight(total_weight_kg))
        errors.extend(self.validate_current_values(current_values))
        errors.extend(self.validate_element_purities())
        return errors

    def validate_total_weight(self, total_weight_kg: float) -> list[str]:
        if total_weight_kg > 0:
            return []

        return ["Toplam metal miktari 0'dan buyuk olmalidir."]

    def validate_current_values(
        self,
        current_values: Mapping[str, float | None],
    ) -> list[str]:
        errors: list[str] = []

        for element in self._element_service.get_active_elements():
            if self._is_missing_current_value(element, current_values):
                errors.append(
                    f"{element.display_name} ({element.key}) icin mevcut deger eksik."
                )

        return errors

    def validate_element_purities(self) -> list[str]:
        errors: list[str] = []

        for element in self._element_service.get_active_elements():
            if not self._is_valid_purity(element.purity):
                errors.append(
                    f"{element.display_name} ({element.key}) safligi gecersiz."
                )

        return errors

    @staticmethod
    def _is_missing_current_value(
        element: Element,
        current_values: Mapping[str, float | None],
    ) -> bool:
        return element.key not in current_values or current_values[element.key] is None

    @staticmethod
    def _is_valid_purity(purity: float) -> bool:
        return 0 < purity <= 100

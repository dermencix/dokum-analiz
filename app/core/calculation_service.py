from __future__ import annotations

from dataclasses import dataclass

from app.core.element_service import ElementService
from app.core.models import Element, Recipe


@dataclass(slots=True)
class ElementCalculationResult:
    element_key: str
    current_value: float
    target_value: float
    required_addition_kg: float
    status: str


class CalculationService:
    def __init__(self, element_service: ElementService | None = None) -> None:
        self._element_service = element_service or ElementService()

    def calculate_required_addition_kg(
        self,
        current_value: float,
        target_value: float,
        total_weight_kg: float,
        purity_percent: float,
    ) -> float:
        if current_value >= target_value:
            return 0.0

        if purity_percent <= 0:
            raise ValueError("Element safligi 0'dan buyuk olmalidir.")

        difference = target_value - current_value
        purity_ratio = purity_percent / 100.0

        return (difference * total_weight_kg) / purity_ratio

    def calculate_for_recipe(
        self,
        recipe: Recipe,
        current_values: dict[str, float],
        total_weight_kg: float,
    ) -> list[ElementCalculationResult]:
        if total_weight_kg <= 0:
            raise ValueError("Toplam metal miktari 0'dan buyuk olmalidir.")

        results: list[ElementCalculationResult] = []

        for element in self._element_service.get_active_elements():
            results.append(
                self._calculate_element_result(
                    element=element,
                    recipe=recipe,
                    current_values=current_values,
                    total_weight_kg=total_weight_kg,
                )
            )

        return results

    def _calculate_element_result(
        self,
        element: Element,
        recipe: Recipe,
        current_values: dict[str, float],
        total_weight_kg: float,
    ) -> ElementCalculationResult:
        if element.key not in current_values:
            raise ValueError(f"Guncel element degeri eksik: {element.key}")

        current_value = current_values[element.key]

        if element.key not in recipe.targets:
            return ElementCalculationResult(
                element_key=element.key,
                current_value=current_value,
                target_value=0.0,
                required_addition_kg=0.0,
                status="no_target",
            )

        target_value = recipe.targets[element.key]
        required_addition_kg = self.calculate_required_addition_kg(
            current_value=current_value,
            target_value=target_value,
            total_weight_kg=total_weight_kg,
            purity_percent=element.purity,
        )

        return ElementCalculationResult(
            element_key=element.key,
            current_value=current_value,
            target_value=target_value,
            required_addition_kg=required_addition_kg,
            status="ok" if required_addition_kg == 0 else "addition_required",
        )

from __future__ import annotations

import pytest

from app.core.calculation_service import CalculationService
from app.core.element_service import ElementService
from app.core.models import Element, Recipe


def _make_element(key: str, purity: float = 100.0) -> Element:
    return Element(
        key=key, display_name=key, active=True,
        purity=purity, aliases=[], unit="%",
    )


def _make_service(*elements: Element) -> CalculationService:
    return CalculationService(ElementService(list(elements)))


def test_no_addition_when_current_exceeds_target():
    svc = _make_service(_make_element("Si", 70.0))
    result = svc.calculate_required_addition_kg(3.0, 2.5, 1000.0, 70.0)
    assert result == 0.0


def test_addition_formula():
    # (target - current) * weight / (purity/100)
    result = CalculationService().calculate_required_addition_kg(0.1, 0.2, 1000.0, 100.0)
    assert abs(result - 0.1 * 1000.0 / 1.0) < 1e-9


def test_zero_purity_raises():
    with pytest.raises(ValueError, match="saflig"):
        CalculationService().calculate_required_addition_kg(0.1, 0.2, 1000.0, 0.0)


def test_no_target_status_for_missing_recipe_key():
    si = _make_element("Si", 70.0)
    mg = _make_element("Mg")
    svc = _make_service(si, mg)

    recipe = Recipe(code="test", display_name="test", aliases=[], targets={"Si": 2.5})
    results = svc.calculate_for_recipe(
        recipe=recipe,
        current_values={"Si": 2.0, "Mg": 0.05},
        total_weight_kg=1000.0,
    )
    by_key = {r.element_key: r for r in results}

    assert by_key["Si"].status == "addition_required"
    assert by_key["Si"].required_addition_kg > 0

    assert by_key["Mg"].status == "no_target"
    assert by_key["Mg"].target_value == 0.0
    assert by_key["Mg"].required_addition_kg == 0.0


def test_ok_status_when_current_meets_target():
    si = _make_element("Si", 70.0)
    svc = _make_service(si)
    recipe = Recipe(code="t", display_name="t", aliases=[], targets={"Si": 2.5})
    results = svc.calculate_for_recipe(
        recipe=recipe,
        current_values={"Si": 3.0},
        total_weight_kg=1000.0,
    )
    assert results[0].status == "ok"
    assert results[0].required_addition_kg == 0.0

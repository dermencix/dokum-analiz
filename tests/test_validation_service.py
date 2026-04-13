from __future__ import annotations

from app.core.element_service import ElementService
from app.core.models import Element
from app.core.validation_service import ValidationService


def _make_element(key: str, purity: float = 100.0) -> Element:
    return Element(
        key=key, display_name=key, active=True,
        purity=purity, aliases=[], unit="%",
    )


def _make_service(*elements: Element) -> ValidationService:
    return ValidationService(ElementService(list(elements)))


def test_valid_input_returns_no_errors():
    svc = _make_service(_make_element("Si"), _make_element("Mn"))
    errors = svc.validate_for_calculation(1000.0, {"Si": 2.5, "Mn": 0.1})
    assert errors == []


def test_zero_weight_returns_error():
    svc = _make_service(_make_element("Si"))
    errors = svc.validate_total_weight(0.0)
    assert len(errors) == 1


def test_missing_current_value_returns_error():
    svc = _make_service(_make_element("Si"), _make_element("Mn"))
    errors = svc.validate_current_values({"Si": 2.5})
    assert len(errors) == 1
    assert "Mn" in errors[0]


def test_none_current_value_returns_error():
    svc = _make_service(_make_element("Si"))
    errors = svc.validate_current_values({"Si": None})
    assert len(errors) == 1


def test_invalid_purity_returns_error():
    svc = _make_service(_make_element("Si", purity=0.0))
    errors = svc.validate_element_purities()
    assert len(errors) == 1

from __future__ import annotations

from app.core.calculation_service import CalculationService
from app.core.element_service import ElementService
from app.core.matching_service import MatchingService
from app.core.recipe_service import RecipeService
from app.core.validation_service import ValidationService
from app.ocr.spectrometer_adapter import adapt_ocr_values_to_core
from app.storage.config_loader import load_elements, load_recipes


def test_ocr_adapter_pipeline_matches_recipe_and_calculates():
    payload = adapt_ocr_values_to_core(
        {
            "si_avg": "2,61",
            "mn_avg": "0,126",
            "cr_avg": "0,008",
            "cu_avg": "0,151",
            "analysis_code": "4GGG 45-03 POTA",
            "sn_avg": "0,010",
        }
    )
    element_service = ElementService(load_elements())
    recipe_service = RecipeService(load_recipes())
    matching_service = MatchingService(recipe_service)
    validation_service = ValidationService(element_service)
    calculation_service = CalculationService(element_service)

    matched_recipe = matching_service.match_recipe_by_analysis_code(
        payload.analysis_code or ""
    )

    assert matched_recipe is not None
    assert matched_recipe.code == "GGG 45-03"

    validation_errors = validation_service.validate_for_calculation(
        1000.0,
        payload.elements,
    )
    assert validation_errors == []

    current_values = {
        key: value for key, value in payload.elements.items() if value is not None
    }
    calculation_results = calculation_service.calculate_for_recipe(
        recipe=matched_recipe,
        current_values=current_values,
        total_weight_kg=1000.0,
    )
    results_by_key = {
        result.element_key: result for result in calculation_results
    }

    assert results_by_key["Si"].status == "ok"
    assert abs(results_by_key["Mn"].required_addition_kg - 20.0) < 1e-9
    assert abs(results_by_key["Cr"].required_addition_kg - 131.42857142857142) < 1e-9
    assert abs(results_by_key["Cu"].required_addition_kg - 149.0) < 1e-9
    assert abs(results_by_key["Sn"].required_addition_kg - 20.0) < 1e-9

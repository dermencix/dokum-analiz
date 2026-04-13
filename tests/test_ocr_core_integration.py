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
            "fe_avg": "192324",
            "c_avg": "3,71",
            "si_avg": "2,61",
            "mn_avg": "0,126",
            "p_avg": "0,0289",
            "s_avg": "0,0088",
            "mg_avg": "0,059",
            "cr_avg": "0,008",
            "ni_avg": "0,012",
            "mo_avg": "<0,0015",
            "cu_avg": "0,151",
            "al_avg": "0,016",
            "ti_avg": "0,002",
            "v_avg": "0,001",
            "nb_avg": "0,005",
            "w_avg": "0,001",
            "co_avg": "0,001",
            "zr_avg": "0,001",
            "b_avg": "0,001",
            "analysis_code": "4GGG 45-03 POTA",
            "sn_avg": "0,010",
            "as_avg": "0,003",
            "pb_avg": "0,001",
            "ce_avg": "0,002",
            "la_avg": "0,005",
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

    # Build current_values for all active elements (OCR'dan gelmeyen -> 0.0)
    active_keys = {e.key for e in element_service.get_active_elements()}
    current_values: dict[str, float] = {}
    for key in active_keys:
        current_values[key] = payload.elements.get(key, 0.0)

    validation_errors = validation_service.validate_for_calculation(
        1000.0,
        current_values,
    )
    assert validation_errors == []

    calculation_results = calculation_service.calculate_for_recipe(
        recipe=matched_recipe,
        current_values=current_values,
        total_weight_kg=1000.0,
    )
    results_by_key = {
        result.element_key: result for result in calculation_results
    }

    # Recipe targets: Si, Mn, Cr, Cu, Sn
    assert results_by_key["Si"].status == "ok"
    assert abs(results_by_key["Mn"].required_addition_kg - 20.0) < 1e-9
    assert abs(results_by_key["Cr"].required_addition_kg - 131.42857142857142) < 1e-9
    assert abs(results_by_key["Cu"].required_addition_kg - 49.0) < 1e-9
    assert abs(results_by_key["Sn"].required_addition_kg - 10.0) < 1e-9

    # Elements without recipe targets should have no_target status
    no_target_keys = active_keys - set(matched_recipe.targets.keys())
    for key in no_target_keys:
        assert results_by_key[key].status == "no_target", f"{key} should be no_target"
        assert results_by_key[key].required_addition_kg == 0.0

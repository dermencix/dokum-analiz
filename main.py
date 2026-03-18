from __future__ import annotations

from app.core.calculation_service import CalculationService
from app.core.element_service import ElementService
from app.core.matching_service import MatchingService
from app.core.models import AppSettings, Element, OCRProfile, Recipe
from app.core.recipe_service import RecipeService
from app.core.validation_service import ValidationService
from app.ocr.spectrometer_adapter import (
    SpectrometerCorePayload,
    adapt_ocr_values_to_core,
)
from app.storage.config_loader import (
    ConfigLoaderError,
    load_app_settings,
    load_elements,
    load_ocr_profiles,
    load_recipes,
    load_ui_settings,
)


def main() -> int:
    try:
        elements = load_elements()
        recipes = load_recipes()
        ocr_profiles = load_ocr_profiles()
        app_settings = load_app_settings()
        ui_settings = load_ui_settings()
        element_service = ElementService(elements)
        recipe_service = RecipeService(recipes)
        matching_service = MatchingService(recipe_service)
        calculation_service = CalculationService(element_service)
        validation_service = ValidationService(element_service)

        _ensure_default_profile_exists(app_settings, ocr_profiles)
        active_elements = _get_active_elements(elements, app_settings)
    except ConfigLoaderError as exc:
        print(f"Baslatma hatasi: {exc}")
        return 1

    print("Config yukleme kontrolu basarili.")
    print(f"Element sayisi: {len(elements)}")
    print(f"Recete sayisi: {len(recipes)}")
    print(f"Varsayilan OCR profili: {app_settings.default_profile}")
    print(f"Aktif elementler: {', '.join(active_elements)}")
    print(f"UI basligi: {ui_settings.window.title}")
    print()

    _run_phase2_demo(
        element_service=element_service,
        matching_service=matching_service,
        calculation_service=calculation_service,
        validation_service=validation_service,
    )
    print()
    _run_phase3_ocr_integration_demo(
        matching_service=matching_service,
        calculation_service=calculation_service,
        validation_service=validation_service,
    )

    return 0


def _ensure_default_profile_exists(
    app_settings: AppSettings,
    ocr_profiles: list[OCRProfile],
) -> None:
    profile_names = {profile.profile_name for profile in ocr_profiles}

    if app_settings.default_profile not in profile_names:
        raise ConfigLoaderError(
            "app_settings.json icindeki varsayilan OCR profili, "
            "ocr_profiles.json icinde bulunamadi: "
            f"{app_settings.default_profile}"
        )


def _get_active_elements(elements: list[Element], app_settings: AppSettings) -> list[str]:
    active_element_map = {element.key: element for element in elements if element.active}
    ordered_keys = [
        key for key in app_settings.active_elements_order if key in active_element_map
    ]
    ordered_key_set = set(ordered_keys)
    remaining_keys = sorted(
        key for key in active_element_map if key not in ordered_key_set
    )

    return ordered_keys + remaining_keys


def _run_phase2_demo(
    element_service: ElementService,
    matching_service: MatchingService,
    calculation_service: CalculationService,
    validation_service: ValidationService,
) -> None:
    active_elements = element_service.get_active_elements()
    active_element_keys = [element.key for element in active_elements]
    example_analysis_code = "40"
    matched_recipe = matching_service.match_recipe_by_analysis_code(example_analysis_code)

    print("Faz 2 servis kontrolu:")
    print(f"Servis aktif elementler: {', '.join(active_element_keys)}")
    print(f"Ornek analiz kodu: {example_analysis_code}")

    if matched_recipe is None:
        print("Eslesen recete bulunamadi.")
        return

    example_total_weight_kg = 1000.0
    example_current_values = _build_example_current_values(active_elements, matched_recipe)
    validation_errors = validation_service.validate_for_calculation(
        example_total_weight_kg,
        example_current_values,
    )

    print(f"Eslesen recete: {matched_recipe.display_name} ({matched_recipe.code})")
    print(f"Ornek toplam kutle: {example_total_weight_kg:.1f} kg")
    print(
        "Ornek mevcut degerler: "
        + ", ".join(
            f"{key}={value:.3f}" for key, value in example_current_values.items()
        )
    )

    if validation_errors:
        print("Validation hatalari:")
        for error in validation_errors:
            print(f"- {error}")
        return

    print("Validation: hata yok.")

    calculation_results = calculation_service.calculate_for_recipe(
        recipe=matched_recipe,
        current_values=example_current_values,
        total_weight_kg=example_total_weight_kg,
    )

    print("Ornek hesaplama sonuclari:")
    for result in calculation_results:
        print(
            f"- {result.element_key}: mevcut={result.current_value:.3f}, "
            f"hedef={result.target_value:.3f}, "
            f"eklenecek={result.required_addition_kg:.3f} kg, "
            f"durum={result.status}"
        )


def _run_phase3_ocr_integration_demo(
    matching_service: MatchingService,
    calculation_service: CalculationService,
    validation_service: ValidationService,
) -> None:
    example_ocr_fields = _build_example_ocr_fields()
    adapted_payload = adapt_ocr_values_to_core(example_ocr_fields)
    example_total_weight_kg = 1000.0
    matched_recipe = matching_service.match_recipe_by_analysis_code(
        adapted_payload.analysis_code or ""
    )

    print("Faz 3 OCR -> Core entegrasyon kontrolu:")
    print(f"Adapted analiz kodu: {adapted_payload.analysis_code}")
    print(
        "Adapted element degerleri: "
        + ", ".join(
            f"{key}={value:.3f}" if value is not None else f"{key}=None"
            for key, value in adapted_payload.elements.items()
        )
    )

    if matched_recipe is None:
        print("Eslesen recete bulunamadi.")
        return

    print(f"Eslesen recete: {matched_recipe.display_name} ({matched_recipe.code})")

    validation_errors = validation_service.validate_for_calculation(
        example_total_weight_kg,
        adapted_payload.elements,
    )
    if validation_errors:
        print("Validation hatalari:")
        for error in validation_errors:
            print(f"- {error}")
        return

    calculation_results = calculation_service.calculate_for_recipe(
        recipe=matched_recipe,
        current_values=_build_calculation_current_values(adapted_payload),
        total_weight_kg=example_total_weight_kg,
    )

    print("OCR entegrasyon hesap sonuclari:")
    for result in calculation_results:
        print(
            f"- {result.element_key}: mevcut={result.current_value:.3f}, "
            f"hedef={result.target_value:.3f}, "
            f"eklenecek={result.required_addition_kg:.3f} kg, "
            f"durum={result.status}"
        )


def _build_example_current_values(
    active_elements: list[Element],
    recipe: Recipe,
) -> dict[str, float]:
    current_values: dict[str, float] = {}

    for index, element in enumerate(active_elements):
        target_value = recipe.targets.get(element.key, 0.0)
        if index % 2 == 0:
            current_values[element.key] = target_value
        else:
            current_values[element.key] = max(target_value - 0.01, 0.0)

    return current_values


def _build_example_ocr_fields() -> dict[str, str]:
    return {
        "si_avg": "2,61",
        "mn_avg": "0,126",
        "cr_avg": "0,008",
        "cu_avg": "0,151",
        "analysis_code": "4GGG 45-03 POTA",
        "sn_avg": "0,010",
    }


def _build_calculation_current_values(
    adapted_payload: SpectrometerCorePayload,
) -> dict[str, float]:
    current_values: dict[str, float] = {}
    missing_keys: list[str] = []

    for key, value in adapted_payload.elements.items():
        if value is None:
            missing_keys.append(key)
            continue

        current_values[key] = value

    if missing_keys:
        raise ValueError(
            "Adapted OCR sonucunda eksik numeric deger var: "
            + ", ".join(sorted(missing_keys))
        )

    return current_values


if __name__ == "__main__":
    raise SystemExit(main())

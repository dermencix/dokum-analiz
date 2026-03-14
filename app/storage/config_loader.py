from __future__ import annotations

from typing import Any

from app.core.models import (
    AppSettings,
    Element,
    OCRProfile,
    OCRRegion,
    Recipe,
    UIAnalysisPageSettings,
    UISettings,
    UIThemeSettings,
    UIWindowSettings,
)
from app.storage.json_store import JsonStoreError, read_json_object
from app.utils.paths import get_config_path


class ConfigLoaderError(Exception):
    """Config yukleme ve modele donusturme hatalari."""


def load_elements() -> list[Element]:
    data = _load_config("element_definitions.json")
    elements_data = _require_list(data, "elements", "element_definitions.json")

    return [
        Element(
            key=_require_str(item, "key", f"element_definitions.json -> elements[{index}]"),
            display_name=_require_str(
                item,
                "display_name",
                f"element_definitions.json -> elements[{index}]",
            ),
            active=_require_bool(
                item,
                "active",
                f"element_definitions.json -> elements[{index}]",
            ),
            purity=_require_float(
                item,
                "purity",
                f"element_definitions.json -> elements[{index}]",
            ),
            aliases=_require_str_list(
                item,
                "aliases",
                f"element_definitions.json -> elements[{index}]",
            ),
            unit=_require_str(item, "unit", f"element_definitions.json -> elements[{index}]"),
        )
        for index, item in enumerate(elements_data)
    ]


def load_recipes() -> list[Recipe]:
    data = _load_config("recipes.json")
    recipes_data = _require_list(data, "recipes", "recipes.json")

    return [
        Recipe(
            code=_require_str(item, "code", f"recipes.json -> recipes[{index}]"),
            display_name=_require_str(
                item,
                "display_name",
                f"recipes.json -> recipes[{index}]",
            ),
            aliases=_require_str_list(item, "aliases", f"recipes.json -> recipes[{index}]"),
            targets=_require_float_mapping(
                item,
                "targets",
                f"recipes.json -> recipes[{index}]",
            ),
        )
        for index, item in enumerate(recipes_data)
    ]


def load_ocr_profiles() -> list[OCRProfile]:
    data = _load_config("ocr_profiles.json")
    profiles_data = _require_list(data, "profiles", "ocr_profiles.json")

    profiles: list[OCRProfile] = []
    for index, item in enumerate(profiles_data):
        context = f"ocr_profiles.json -> profiles[{index}]"
        element_regions_data = _require_mapping(item, "element_regions", context)
        element_regions = {
            element_key: _parse_region(region_data, f"{context} -> element_regions['{element_key}']")
            for element_key, region_data in element_regions_data.items()
        }
        profiles.append(
            OCRProfile(
                profile_name=_require_str(item, "profile_name", context),
                description=_require_str(item, "description", context),
                analysis_code_region=_parse_region(
                    _require_mapping(item, "analysis_code_region", context),
                    f"{context} -> analysis_code_region",
                ),
                element_regions=element_regions,
            )
        )

    return profiles


def load_app_settings() -> AppSettings:
    data = _load_config("app_settings.json")

    return AppSettings(
        default_profile=_require_str(data, "default_profile", "app_settings.json"),
        debug_mode=_require_bool(data, "debug_mode", "app_settings.json"),
        show_ocr_warnings=_require_bool(data, "show_ocr_warnings", "app_settings.json"),
        treat_less_than_values_as_zero=_require_bool(
            data,
            "treat_less_than_values_as_zero",
            "app_settings.json",
        ),
        auto_select_recipe_on_exact_match=_require_bool(
            data,
            "auto_select_recipe_on_exact_match",
            "app_settings.json",
        ),
        allow_manual_override=_require_bool(
            data,
            "allow_manual_override",
            "app_settings.json",
        ),
        active_elements_order=_require_str_list(
            data,
            "active_elements_order",
            "app_settings.json",
        ),
    )


def load_ui_settings() -> UISettings:
    data = _load_config("ui_settings.json")
    window_data = _require_mapping(data, "window", "ui_settings.json")
    theme_data = _require_mapping(data, "theme", "ui_settings.json")
    analysis_page_data = _require_mapping(data, "analysis_page", "ui_settings.json")

    return UISettings(
        window=UIWindowSettings(
            title=_require_str(window_data, "title", "ui_settings.json -> window"),
            width=_require_int(window_data, "width", "ui_settings.json -> window"),
            height=_require_int(window_data, "height", "ui_settings.json -> window"),
        ),
        theme=UIThemeSettings(
            mode=_require_str(theme_data, "mode", "ui_settings.json -> theme"),
        ),
        analysis_page=UIAnalysisPageSettings(
            show_debug_panel=_require_bool(
                analysis_page_data,
                "show_debug_panel",
                "ui_settings.json -> analysis_page",
            ),
            show_ocr_preview=_require_bool(
                analysis_page_data,
                "show_ocr_preview",
                "ui_settings.json -> analysis_page",
            ),
        ),
    )


def _load_config(filename: str) -> dict[str, Any]:
    try:
        config_path = get_config_path(filename)
        return read_json_object(config_path)
    except (FileNotFoundError, JsonStoreError) as exc:
        raise ConfigLoaderError(str(exc)) from exc


def _parse_region(region_data: Any, context: str) -> OCRRegion:
    if not isinstance(region_data, dict):
        raise ConfigLoaderError(f"{context} alani nesne olmalidir.")

    return OCRRegion(
        x=_require_float(region_data, "x", context),
        y=_require_float(region_data, "y", context),
        w=_require_float(region_data, "w", context),
        h=_require_float(region_data, "h", context),
    )


def _require_mapping(data: dict[str, Any], key: str, context: str) -> dict[str, Any]:
    value = _require_value(data, key, context)

    if not isinstance(value, dict):
        raise ConfigLoaderError(f"{context} icindeki '{key}' alani nesne olmalidir.")

    return value


def _require_list(data: dict[str, Any], key: str, context: str) -> list[dict[str, Any]]:
    value = _require_value(data, key, context)

    if not isinstance(value, list):
        raise ConfigLoaderError(f"{context} icindeki '{key}' alani liste olmalidir.")

    result: list[dict[str, Any]] = []
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            raise ConfigLoaderError(
                f"{context} icindeki '{key}[{index}]' kaydi nesne olmalidir."
            )
        result.append(item)

    return result


def _require_str(data: dict[str, Any], key: str, context: str) -> str:
    value = _require_value(data, key, context)

    if not isinstance(value, str):
        raise ConfigLoaderError(f"{context} icindeki '{key}' alani metin olmalidir.")

    return value


def _require_bool(data: dict[str, Any], key: str, context: str) -> bool:
    value = _require_value(data, key, context)

    if not isinstance(value, bool):
        raise ConfigLoaderError(f"{context} icindeki '{key}' alani true/false olmalidir.")

    return value


def _require_int(data: dict[str, Any], key: str, context: str) -> int:
    value = _require_value(data, key, context)

    if not isinstance(value, int) or isinstance(value, bool):
        raise ConfigLoaderError(f"{context} icindeki '{key}' alani tam sayi olmalidir.")

    return value


def _require_float(data: dict[str, Any], key: str, context: str) -> float:
    value = _require_value(data, key, context)

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ConfigLoaderError(f"{context} icindeki '{key}' alani sayi olmalidir.")

    return float(value)


def _require_str_list(data: dict[str, Any], key: str, context: str) -> list[str]:
    value = _require_value(data, key, context)

    if not isinstance(value, list):
        raise ConfigLoaderError(f"{context} icindeki '{key}' alani liste olmalidir.")

    result: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str):
            raise ConfigLoaderError(
                f"{context} icindeki '{key}[{index}]' alani metin olmalidir."
            )
        result.append(item)

    return result


def _require_float_mapping(data: dict[str, Any], key: str, context: str) -> dict[str, float]:
    value = _require_mapping(data, key, context)
    result: dict[str, float] = {}

    for item_key, item_value in value.items():
        if not isinstance(item_key, str):
            raise ConfigLoaderError(
                f"{context} icindeki '{key}' sozluk anahtarlari metin olmalidir."
            )
        if isinstance(item_value, bool) or not isinstance(item_value, (int, float)):
            raise ConfigLoaderError(
                f"{context} icindeki '{key}.{item_key}' degeri sayi olmalidir."
            )
        result[item_key] = float(item_value)

    return result


def _require_value(data: dict[str, Any], key: str, context: str) -> Any:
    if key not in data:
        raise ConfigLoaderError(f"{context} icinde zorunlu '{key}' alani eksik.")

    return data[key]

from __future__ import annotations

from app.core.models import AppSettings, Element, OCRProfile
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


if __name__ == "__main__":
    raise SystemExit(main())

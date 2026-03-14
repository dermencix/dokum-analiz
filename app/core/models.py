from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class Element:
    key: str
    display_name: str
    active: bool
    purity: float
    aliases: list[str] = field(default_factory=list)
    unit: str = "%"


@dataclass(slots=True)
class Recipe:
    code: str
    display_name: str
    aliases: list[str] = field(default_factory=list)
    targets: dict[str, float] = field(default_factory=dict)


@dataclass(slots=True)
class OCRRegion:
    x: float
    y: float
    w: float
    h: float


@dataclass(slots=True)
class OCRProfile:
    profile_name: str
    description: str
    analysis_code_region: OCRRegion
    element_regions: dict[str, OCRRegion] = field(default_factory=dict)


@dataclass(slots=True)
class AppSettings:
    default_profile: str
    debug_mode: bool
    show_ocr_warnings: bool
    treat_less_than_values_as_zero: bool
    auto_select_recipe_on_exact_match: bool
    allow_manual_override: bool
    active_elements_order: list[str] = field(default_factory=list)


@dataclass(slots=True)
class UIWindowSettings:
    title: str
    width: int
    height: int


@dataclass(slots=True)
class UIThemeSettings:
    mode: str


@dataclass(slots=True)
class UIAnalysisPageSettings:
    show_debug_panel: bool
    show_ocr_preview: bool


@dataclass(slots=True)
class UISettings:
    window: UIWindowSettings
    theme: UIThemeSettings
    analysis_page: UIAnalysisPageSettings


__all__ = [
    "AppSettings",
    "Element",
    "OCRProfile",
    "OCRRegion",
    "Recipe",
    "UIAnalysisPageSettings",
    "UISettings",
    "UIThemeSettings",
    "UIWindowSettings",
]

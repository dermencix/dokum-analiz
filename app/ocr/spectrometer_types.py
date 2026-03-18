from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

FieldKind = Literal["numeric", "text"]
Region = tuple[int, int, int, int]


@dataclass(frozen=True, slots=True)
class OCRFieldSpec:
    field_name: str
    core_key: str
    region: Region
    kind: FieldKind
    expected_decimals: int | None
    preprocess_profile: str
    normalizer: str
    psm_modes: tuple[int, ...]
    tesseract_whitelist: str
    score_threshold: int = 0


@dataclass(frozen=True, slots=True)
class OCRCandidate:
    raw: str
    normalized: str
    score: int
    selected_variant: str
    psm: int


@dataclass(frozen=True, slots=True)
class OCRFieldResult:
    field_name: str
    core_key: str
    region: Region
    kind: FieldKind
    value: str
    raw: str
    normalized: str
    score: int
    selected_variant: str
    psm: int
    score_threshold: int = 0

    def to_debug_meta(self) -> dict[str, Any]:
        return {
            "raw": self.raw,
            "normalized": self.normalized,
            "score": self.score,
            "selected_variant": self.selected_variant,
            "psm": self.psm,
            "score_threshold": self.score_threshold,
            "region": self.region,
        }


@dataclass(frozen=True, slots=True)
class OCRReadResult:
    fields: dict[str, OCRFieldResult]

    def values(self) -> dict[str, str]:
        return {
            field_name: field_result.value
            for field_name, field_result in self.fields.items()
        }

    def debug_meta(self) -> dict[str, dict[str, Any]]:
        return {
            field_name: field_result.to_debug_meta()
            for field_name, field_result in self.fields.items()
        }

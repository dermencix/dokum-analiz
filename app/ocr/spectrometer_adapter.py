from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Mapping

from app.ocr.spectrometer_regions import FIELD_SPECS
from app.ocr.spectrometer_types import OCRReadResult


@dataclass(frozen=True, slots=True)
class SpectrometerCorePayload:
    analysis_code: str | None
    elements: dict[str, float | None] = field(default_factory=dict)
    raw_fields: dict[str, str] = field(default_factory=dict)


def parse_numeric_ocr_value(value: str) -> float | None:
    text = value.strip().replace(" ", "")
    if not text:
        return None

    if text.startswith("<"):
        return 0.0

    normalized = text.replace(".", ",")
    if not re.fullmatch(r"\d+(,\d+)?", normalized):
        return None

    return float(normalized.replace(",", "."))


def adapt_ocr_values_to_core(
    ocr_values: Mapping[str, str],
) -> SpectrometerCorePayload:
    elements: dict[str, float | None] = {}
    analysis_code: str | None = None

    for field_name, value in ocr_values.items():
        field_spec = FIELD_SPECS.get(field_name)
        if field_spec is None:
            raise KeyError(f"Bilinmeyen OCR field: {field_name}")

        if field_spec.kind == "text":
            analysis_code = value
            continue

        elements[field_spec.core_key] = parse_numeric_ocr_value(value)

    return SpectrometerCorePayload(
        analysis_code=analysis_code,
        elements=elements,
        raw_fields=dict(ocr_values),
    )


def adapt_read_result_to_core(read_result: OCRReadResult) -> SpectrometerCorePayload:
    return adapt_ocr_values_to_core(read_result.values())

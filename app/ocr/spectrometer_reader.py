from __future__ import annotations

import cv2
import pytesseract

from app.ocr.spectrometer_adapter import (
    SpectrometerCorePayload,
    adapt_read_result_to_core,
)
from app.ocr.spectrometer_normalize import normalize_text, score_text
from app.ocr.spectrometer_preprocess import get_preprocess_variants
from app.ocr.spectrometer_regions import FIELD_SPECS
from app.ocr.spectrometer_types import (
    OCRCandidate,
    OCRFieldResult,
    OCRFieldSpec,
    OCRReadResult,
)


def read_spectrometer_fields(image_path: str, include_debug: bool = False) -> dict:
    read_result = read_spectrometer_result(image_path)
    values = read_result.values()

    if not include_debug:
        return values

    return {
        "values": values,
        "debug": read_result.debug_meta(),
    }


def read_spectrometer_result(image_path: str) -> OCRReadResult:
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Gorsel bulunamadi: {image_path}")

    results: dict[str, OCRFieldResult] = {}

    for field_name, field_spec in FIELD_SPECS.items():
        x, y, w, h = field_spec.region
        crop = img[y : y + h, x : x + w]
        results[field_name] = _read_field(field_spec, crop)

    return OCRReadResult(fields=results)


def read_spectrometer_core_payload(image_path: str) -> SpectrometerCorePayload:
    return adapt_read_result_to_core(read_spectrometer_result(image_path))


def _read_field(field_spec: OCRFieldSpec, crop) -> OCRFieldResult:
    best_candidate = _select_best_candidate(_collect_candidates(field_spec, crop))

    return OCRFieldResult(
        field_name=field_spec.field_name,
        core_key=field_spec.core_key,
        region=field_spec.region,
        kind=field_spec.kind,
        value=best_candidate.normalized,
        raw=best_candidate.raw,
        normalized=best_candidate.normalized,
        score=best_candidate.score,
        selected_variant=best_candidate.selected_variant,
        psm=best_candidate.psm,
        score_threshold=field_spec.score_threshold,
    )


def _collect_candidates(field_spec: OCRFieldSpec, crop) -> list[OCRCandidate]:
    candidates: list[OCRCandidate] = []

    for variant_name, image_variant in get_preprocess_variants(
        field_spec.preprocess_profile,
        crop,
    ):
        for psm in field_spec.psm_modes:
            config = _build_tesseract_config(field_spec, psm)
            raw = pytesseract.image_to_string(image_variant, config=config)
            normalized = normalize_text(field_spec.normalizer, raw)
            score = score_text(
                field_spec.normalizer,
                normalized,
                expected_decimals=field_spec.expected_decimals,
            )
            candidates.append(
                OCRCandidate(
                    raw=raw,
                    normalized=normalized,
                    score=score,
                    selected_variant=variant_name,
                    psm=psm,
                )
            )

    return candidates


def _select_best_candidate(candidates: list[OCRCandidate]) -> OCRCandidate:
    if not candidates:
        raise ValueError("OCR icin hic aday olusturulamadi.")

    return max(candidates, key=lambda candidate: candidate.score)


def _build_tesseract_config(field_spec: OCRFieldSpec, psm: int) -> str:
    return (
        f"--psm {psm} "
        f"-c tessedit_char_whitelist={field_spec.tesseract_whitelist}"
    )

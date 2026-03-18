from __future__ import annotations

from app.ocr.spectrometer_types import OCRFieldSpec

NUMERIC_WHITELIST = "0123456789,"
TEXT_WHITELIST = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789- "

FIELD_SPECS = {
    "si_avg": OCRFieldSpec(
        field_name="si_avg",
        core_key="Si",
        region=(301, 215, 32, 14),
        kind="numeric",
        expected_decimals=2,
        preprocess_profile="numeric",
        normalizer="numeric",
        psm_modes=(7, 8),
        tesseract_whitelist=NUMERIC_WHITELIST,
    ),
    "mn_avg": OCRFieldSpec(
        field_name="mn_avg",
        core_key="Mn",
        region=(366, 215, 45, 15),
        kind="numeric",
        expected_decimals=3,
        preprocess_profile="numeric",
        normalizer="numeric",
        psm_modes=(7, 8),
        tesseract_whitelist=NUMERIC_WHITELIST,
    ),
    "cr_avg": OCRFieldSpec(
        field_name="cr_avg",
        core_key="Cr",
        region=(660, 214, 46, 16),
        kind="numeric",
        expected_decimals=3,
        preprocess_profile="numeric",
        normalizer="numeric",
        psm_modes=(7, 8),
        tesseract_whitelist=NUMERIC_WHITELIST,
    ),
    "cu_avg": OCRFieldSpec(
        field_name="cu_avg",
        core_key="Cu",
        region=(883, 214, 45, 15),
        kind="numeric",
        expected_decimals=3,
        preprocess_profile="numeric",
        normalizer="numeric",
        psm_modes=(7, 8),
        tesseract_whitelist=NUMERIC_WHITELIST,
    ),
    "analysis_code": OCRFieldSpec(
        field_name="analysis_code",
        core_key="analysis_code",
        region=(842, 129, 128, 14),
        kind="text",
        expected_decimals=None,
        preprocess_profile="text",
        normalizer="analysis_code",
        psm_modes=(7, 8),
        tesseract_whitelist=TEXT_WHITELIST,
    ),
    "sn_avg": OCRFieldSpec(
        field_name="sn_avg",
        core_key="Sn",
        region=(217, 470, 45, 15),
        kind="numeric",
        expected_decimals=3,
        preprocess_profile="numeric",
        normalizer="numeric",
        psm_modes=(7, 8),
        tesseract_whitelist=NUMERIC_WHITELIST,
    ),
}

REGIONS = {
    field_name: field_spec.region
    for field_name, field_spec in FIELD_SPECS.items()
}

EXPECTED_DECIMALS = {
    field_name: field_spec.expected_decimals
    for field_name, field_spec in FIELD_SPECS.items()
    if field_spec.expected_decimals is not None
}

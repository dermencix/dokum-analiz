from __future__ import annotations

import numpy as np

from app.ocr.spectrometer_adapter import adapt_ocr_values_to_core, parse_numeric_ocr_value
from app.ocr.spectrometer_reader import read_spectrometer_fields
from app.ocr.spectrometer_regions import FIELD_SPECS
from app.ocr.spectrometer_types import OCRCandidate


def test_field_specs_keep_pixel_based_baseline_contract():
    assert FIELD_SPECS["si_avg"].region == (301, 215, 32, 14)
    assert FIELD_SPECS["mn_avg"].region == (366, 215, 45, 15)
    assert FIELD_SPECS["cr_avg"].region == (660, 214, 46, 16)
    assert FIELD_SPECS["cu_avg"].region == (883, 214, 45, 15)
    assert FIELD_SPECS["analysis_code"].region == (842, 129, 128, 14)
    assert FIELD_SPECS["sn_avg"].region == (217, 470, 45, 15)
    assert FIELD_SPECS["si_avg"].expected_decimals == 2
    assert FIELD_SPECS["mn_avg"].expected_decimals == 3
    assert FIELD_SPECS["cr_avg"].expected_decimals == 3
    assert FIELD_SPECS["cu_avg"].expected_decimals == 3
    assert FIELD_SPECS["sn_avg"].expected_decimals == 3


def test_read_spectrometer_fields_preserves_baseline_values_and_debug_meta(monkeypatch):
    baseline_candidates = {
        "si_avg": [
            OCRCandidate("2.61\n", "2,61", 140, "gray_x3", 7),
            OCRCandidate("2,6\n", "2,6", 10, "otsu_x3", 8),
        ],
        "mn_avg": [
            OCRCandidate("0,126\n", "0,126", 120, "gray_x3", 7),
            OCRCandidate("0,12\n", "0,12", 10, "otsu_x3", 8),
        ],
        "cr_avg": [
            OCRCandidate("0,008\n", "0,008", 120, "gray_x3", 7),
            OCRCandidate("0,00\n", "0,00", 10, "otsu_x3", 8),
        ],
        "cu_avg": [
            OCRCandidate("0,151\n", "0,151", 120, "gray_x3", 7),
            OCRCandidate("0,15\n", "0,15", 10, "otsu_x3", 8),
        ],
        "analysis_code": [
            OCRCandidate("4GGG45-03POTA\n", "4GGG 45-03 POTA", 160, "gray_x3", 7),
            OCRCandidate("4GG645-03POIA\n", "4GG4 45-03 POTA", 20, "otsu_x3", 8),
        ],
        "sn_avg": [
            OCRCandidate("0,010\n", "0,010", 120, "gray_x3", 7),
            OCRCandidate("0,01\n", "0,01", 10, "otsu_x3", 8),
        ],
    }

    monkeypatch.setattr(
        "app.ocr.spectrometer_reader.cv2.imread",
        lambda _: np.zeros((600, 1000, 3), dtype=np.uint8),
    )
    monkeypatch.setattr(
        "app.ocr.spectrometer_reader._collect_candidates",
        lambda field_spec, crop: baseline_candidates[field_spec.field_name],
    )

    values = read_spectrometer_fields("baseline.png")
    values_with_debug = read_spectrometer_fields("baseline.png", include_debug=True)

    assert values == {
        "si_avg": "2,61",
        "mn_avg": "0,126",
        "cr_avg": "0,008",
        "cu_avg": "0,151",
        "analysis_code": "4GGG 45-03 POTA",
        "sn_avg": "0,010",
    }
    assert values_with_debug["values"] == values
    assert values_with_debug["debug"]["analysis_code"]["selected_variant"] == "gray_x3"
    assert values_with_debug["debug"]["analysis_code"]["psm"] == 7
    assert values_with_debug["debug"]["si_avg"]["raw"] == "2.61\n"


def test_adapt_ocr_values_to_core_payload_parses_numeric_fields():
    payload = adapt_ocr_values_to_core(
        {
            "si_avg": "2,61",
            "mn_avg": "0,126",
            "cr_avg": "<0,002",
            "cu_avg": "0,151",
            "analysis_code": "4GGG 45-03 POTA",
            "sn_avg": "0,010",
        }
    )

    assert payload.analysis_code == "4GGG 45-03 POTA"
    assert payload.elements == {
        "Si": 2.61,
        "Mn": 0.126,
        "Cr": 0.0,
        "Cu": 0.151,
        "Sn": 0.01,
    }
    assert payload.raw_fields["cr_avg"] == "<0,002"
    assert parse_numeric_ocr_value(" ") is None
    assert parse_numeric_ocr_value("<0,002") == 0.0

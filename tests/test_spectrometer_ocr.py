from __future__ import annotations

import numpy as np

from app.ocr.spectrometer_adapter import adapt_ocr_values_to_core, parse_numeric_ocr_value
from app.ocr.spectrometer_reader import read_spectrometer_fields
from app.ocr.spectrometer_regions import FIELD_SPECS
from app.ocr.spectrometer_types import OCRCandidate


def test_field_specs_keep_pixel_based_baseline_contract():
    assert FIELD_SPECS["fe_avg"].region == (134, 212, 54, 16)
    assert FIELD_SPECS["c_avg"].region == (226, 211, 34, 20)
    assert FIELD_SPECS["si_avg"].region == (301, 214, 32, 15)
    assert FIELD_SPECS["mn_avg"].region == (366, 214, 45, 16)
    assert FIELD_SPECS["p_avg"].region == (431, 212, 53, 19)
    assert FIELD_SPECS["s_avg"].region == (505, 212, 54, 18)
    assert FIELD_SPECS["mg_avg"].region == (587, 212, 45, 18)
    assert FIELD_SPECS["cr_avg"].region == (658, 211, 48, 19)
    assert FIELD_SPECS["ni_avg"].region == (727, 211, 53, 20)
    assert FIELD_SPECS["mo_avg"].region == (793, 212, 61, 19)
    assert FIELD_SPECS["cu_avg"].region == (883, 214, 45, 15)
    assert FIELD_SPECS["al_avg"].region == (957, 212, 46, 19)
    assert FIELD_SPECS["ti_avg"].region == (1029, 211, 48, 20)
    assert FIELD_SPECS["v_avg"].region == (1103, 211, 49, 18)
    assert FIELD_SPECS["nb_avg"].region == (1168, 211, 58, 19)
    assert FIELD_SPECS["w_avg"].region == (1245, 211, 54, 20)
    assert FIELD_SPECS["co_avg"].region == (1318, 212, 55, 18)
    assert FIELD_SPECS["zr_avg"].region == (1396, 211, 49, 19)
    assert FIELD_SPECS["b_avg"].region == (1457, 211, 63, 19)
    assert FIELD_SPECS["analysis_code"].region == (842, 127, 128, 16)
    assert FIELD_SPECS["sn_avg"].region == (217, 468, 45, 17)
    assert FIELD_SPECS["as_avg"].region == (133, 466, 56, 19)
    assert FIELD_SPECS["pb_avg"].region == (273, 466, 63, 20)
    assert FIELD_SPECS["ce_avg"].region == (354, 466, 58, 20)
    assert FIELD_SPECS["la_avg"].region == (433, 466, 51, 20)
    assert FIELD_SPECS["fe_avg"].expected_decimals == 0
    assert FIELD_SPECS["c_avg"].expected_decimals == 2
    assert FIELD_SPECS["si_avg"].expected_decimals == 2
    assert FIELD_SPECS["mn_avg"].expected_decimals == 3
    assert FIELD_SPECS["p_avg"].expected_decimals == 4
    assert FIELD_SPECS["s_avg"].expected_decimals == 4
    assert FIELD_SPECS["cr_avg"].expected_decimals == 3
    assert FIELD_SPECS["cu_avg"].expected_decimals == 3
    assert FIELD_SPECS["sn_avg"].expected_decimals == 3


def _make_candidate(normalized: str, raw: str | None = None) -> list[OCRCandidate]:
    if raw is None:
        raw = normalized + "\n"
    return [
        OCRCandidate(raw, normalized, 140, "gray_x3", 7),
        OCRCandidate(raw, normalized, 10, "otsu_x3", 8),
    ]


def test_read_spectrometer_fields_preserves_baseline_values_and_debug_meta(monkeypatch):
    baseline_candidates = {
        "fe_avg": _make_candidate("192324"),
        "c_avg": _make_candidate("3,71"),
        "si_avg": _make_candidate("2,61", "2.61\n"),
        "mn_avg": _make_candidate("0,126"),
        "p_avg": _make_candidate("0,0289"),
        "s_avg": _make_candidate("0,0088"),
        "mg_avg": _make_candidate("0,059"),
        "cr_avg": _make_candidate("0,008"),
        "ni_avg": _make_candidate("0,012"),
        "mo_avg": _make_candidate("<0,0015"),
        "cu_avg": _make_candidate("0,151"),
        "al_avg": _make_candidate("0,016"),
        "ti_avg": _make_candidate("0,002"),
        "v_avg": _make_candidate("0,001"),
        "nb_avg": _make_candidate("0,005"),
        "w_avg": _make_candidate("0,001"),
        "co_avg": _make_candidate("0,001"),
        "zr_avg": _make_candidate("0,001"),
        "b_avg": _make_candidate("0,001"),
        "analysis_code": [
            OCRCandidate("4GGG45-03POTA\n", "4GGG 45-03 POTA", 160, "gray_x3", 7),
            OCRCandidate("4GG645-03POIA\n", "4GG4 45-03 POTA", 20, "otsu_x3", 8),
        ],
        "sn_avg": _make_candidate("0,010"),
        "as_avg": _make_candidate("0,003"),
        "pb_avg": _make_candidate("0,001"),
        "ce_avg": _make_candidate("0,002"),
        "la_avg": _make_candidate("0,005"),
    }

    monkeypatch.setattr(
        "app.ocr.spectrometer_reader.cv2.imread",
        lambda _: np.zeros((700, 1600, 3), dtype=np.uint8),
    )
    monkeypatch.setattr(
        "app.ocr.spectrometer_reader._collect_candidates",
        lambda field_spec, crop: baseline_candidates[field_spec.field_name],
    )

    values = read_spectrometer_fields("baseline.png")
    values_with_debug = read_spectrometer_fields("baseline.png", include_debug=True)

    assert values == {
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

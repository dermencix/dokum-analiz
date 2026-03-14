import cv2
import pytesseract

from app.ocr.spectrometer_regions import REGIONS, EXPECTED_DECIMALS
from app.ocr.spectrometer_preprocess import (
    preprocess_variants_numeric,
    preprocess_variants_text,
)
from app.ocr.spectrometer_normalize import (
    clean_numeric_text,
    normalize_analysis_code,
    score_numeric,
    score_analysis,
)

def get_best_numeric(crop, expected_decimals=None):
    configs = [
        r'--psm 7 -c tessedit_char_whitelist=0123456789,',
        r'--psm 8 -c tessedit_char_whitelist=0123456789,',
    ]

    candidates = []

    for variant_name, img in preprocess_variants_numeric(crop):
        for config in configs:
            raw = pytesseract.image_to_string(img, config=config)
            cleaned = clean_numeric_text(raw)
            score = score_numeric(cleaned, expected_decimals=expected_decimals)
            candidates.append((variant_name, cleaned, score))

    candidates.sort(key=lambda x: x[2], reverse=True)
    return candidates[0]

def get_best_analysis(crop):
    configs = [
        r'--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789- ',
        r'--psm 8 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789- ',
    ]

    candidates = []

    for variant_name, img in preprocess_variants_text(crop):
        for config in configs:
            raw = pytesseract.image_to_string(img, config=config)
            cleaned = normalize_analysis_code(raw)
            score = score_analysis(cleaned)
            candidates.append((variant_name, cleaned, score))

    candidates.sort(key=lambda x: x[2], reverse=True)
    return candidates[0]

def read_spectrometer_fields(image_path: str) -> dict:
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Gorsel bulunamadi: {image_path}")

    results = {}

    for field_name, region in REGIONS.items():
        x, y, w, h = region
        crop = img[y:y+h, x:x+w]

        if field_name == "analysis_code":
            best = get_best_analysis(crop)
        else:
            expected_decimals = EXPECTED_DECIMALS.get(field_name)
            best = get_best_numeric(crop, expected_decimals=expected_decimals)

        results[field_name] = best[1]

    return results
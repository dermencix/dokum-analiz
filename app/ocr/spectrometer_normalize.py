import re


def clean_numeric_text(text):
    text = text.strip()
    text = text.replace(" ", "")
    text = text.replace(".", ",")
    text = text.replace("U", "0")
    text = text.replace("u", "0")
    text = text.replace("O", "0")
    text = text.replace("o", "0")
    text = text.replace("I", "1")
    text = text.replace("l", "1")
    return text


def normalize_analysis_code(text):
    text = text.strip().upper()
    text = re.sub(r"\s+", "", text)

    text = text.replace("POIA", "POTA")
    text = text.replace("G6G6G", "GGG")
    text = text.replace("6GGG", "4GGG")

    m = re.fullmatch(r"([A-Z0-9]+)(\d{2}-\d{2})([A-Z]+)", text)
    if m:
        return f"{m.group(1)} {m.group(2)} {m.group(3)}"

    return text


def score_numeric(text, expected_decimals=None):
    score = 0

    if re.fullmatch(r"\d,\d{2}", text):
        score += 100
    elif re.fullmatch(r"\d,\d{3}", text):
        score += 80
    elif re.fullmatch(r"\d,\d{4}", text):
        score += 80
    elif re.fullmatch(r"\d+,\d{2,4}", text):
        score += 50

    if "," in text:
        score += 10

    if expected_decimals is not None:
        parts = text.split(",")
        if len(parts) == 2 and len(parts[1]) == expected_decimals:
            score += 30

    return score


def score_analysis(text):
    score = 0

    if re.fullmatch(r"[A-Z0-9]+ \d{2}-\d{2} [A-Z]+", text):
        score += 100
    if "POTA" in text:
        score += 20
    if "GGG" in text:
        score += 20
    if re.search(r"\b\d{2}-\d{2}\b", text):
        score += 20

    return score


def normalize_text(normalizer_name, text):
    normalizers = {
        "numeric": clean_numeric_text,
        "analysis_code": normalize_analysis_code,
    }

    try:
        return normalizers[normalizer_name](text)
    except KeyError as exc:
        raise ValueError(f"Bilinmeyen normalizer: {normalizer_name}") from exc


def score_text(normalizer_name, text, expected_decimals=None):
    if normalizer_name == "numeric":
        return score_numeric(text, expected_decimals=expected_decimals)
    if normalizer_name == "analysis_code":
        return score_analysis(text)

    raise ValueError(f"Bilinmeyen scoring profile: {normalizer_name}")

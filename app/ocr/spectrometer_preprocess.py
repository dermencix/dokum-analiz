import cv2


def preprocess_variants_numeric(crop):
    gray_x3 = _grayscale_resize_x3(crop)
    variants = [("gray_x3", gray_x3)]

    v2 = cv2.threshold(gray_x3, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    variants.append(("otsu_x3", v2))

    v3_base = cv2.GaussianBlur(gray_x3, (3, 3), 0)
    v3 = cv2.threshold(v3_base, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    variants.append(("blur_otsu_x3", v3))

    return variants


def preprocess_variants_text(crop):
    gray_x3 = _grayscale_resize_x3(crop)
    variants = [("gray_x3", gray_x3)]

    v2 = cv2.threshold(gray_x3, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    variants.append(("otsu_x3", v2))

    v3_base = cv2.bilateralFilter(gray_x3, 5, 75, 75)
    v3 = cv2.threshold(v3_base, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    variants.append(("bilateral_otsu_x3", v3))

    return variants


def get_preprocess_variants(profile_name, crop):
    preprocessors = {
        "numeric": preprocess_variants_numeric,
        "text": preprocess_variants_text,
    }

    try:
        return preprocessors[profile_name](crop)
    except KeyError as exc:
        raise ValueError(f"Bilinmeyen preprocess profile: {profile_name}") from exc


def _grayscale_resize_x3(crop):
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    return cv2.resize(gray, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)

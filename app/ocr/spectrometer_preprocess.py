import cv2

def preprocess_variants_numeric(crop):
    variants = []

    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

    v1 = cv2.resize(gray, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    variants.append(("gray_x3", v1))

    v2 = cv2.threshold(v1, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    variants.append(("otsu_x3", v2))

    v3_base = cv2.GaussianBlur(v1, (3, 3), 0)
    v3 = cv2.threshold(v3_base, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    variants.append(("blur_otsu_x3", v3))

    return variants

def preprocess_variants_text(crop):
    variants = []

    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

    v1 = cv2.resize(gray, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    variants.append(("gray_x3", v1))

    v2 = cv2.threshold(v1, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    variants.append(("otsu_x3", v2))

    v3_base = cv2.bilateralFilter(v1, 5, 75, 75)
    v3 = cv2.threshold(v3_base, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    variants.append(("bilateral_otsu_x3", v3))

    return variants
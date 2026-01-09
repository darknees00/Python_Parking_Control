import re


def normalize_plate(s: str) -> str:
    """
    Chuẩn hóa biển số:
    - Giữ dấu '-' nếu có
    - Loại bỏ ký tự rác
    - Sửa nhầm O -> 0 khi cần
    """
    if not s:
        return ""

    s = s.upper().strip()

    # chỉ giữ A-Z, 0-9 và dấu -
    s = re.sub(r"[^A-Z0-9\-]", "", s)

    # bỏ dấu - dư (chỉ cho phép 1 dấu -)
    if s.count("-") > 1:
        s = s.replace("-", "")

    # nếu nhiều số → hay nhầm O -> 0
    if sum(c.isdigit() for c in s) >= 2:
        s = s.replace("O", "0")

    return s


# ======================
# REGEX THAM KHẢO
# ======================

# Việt Nam (một số dạng phổ biến)
VN_PATTERNS = [
    re.compile(r"^\d{2}[A-Z]\-\d{4,6}$"),   # 30F-12345
    re.compile(r"^\d{2}[A-Z]{1,2}\d{4,6}$"),# 30F12345 / 30AA12345
]

# Đài Loan (dạng mới & cũ)
TW_PATTERNS = [
    re.compile(r"^\d{4}\-[A-Z]{2}$"),       # 1051-K7 ✅
    re.compile(r"^[A-Z]{3}\d{4}$"),         # ABC1234
    re.compile(r"^[A-Z]{2}\d{4,5}$"),       # AB1234 / AB12345
]


def guess_country(plate: str) -> str:
    for p in VN_PATTERNS:
        if p.match(plate):
            return "VN"
    for p in TW_PATTERNS:
        if p.match(plate):
            return "TW"
    return "UNKNOWN"


def looks_like_plate(plate: str) -> bool:
    """
    Rule nhẹ để loại rác OCR
    """
    if not plate:
        return False

    # bỏ - khi check độ dài
    p = plate.replace("-", "")

    if len(p) < 5 or len(p) > 10:
        return False

    digits = sum(ch.isdigit() for ch in p)
    letters = sum(ch.isalpha() for ch in p)

    if digits < 2 or letters < 1:
        return False

    return True

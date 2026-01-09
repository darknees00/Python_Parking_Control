import cv2
import numpy as np


def clamp_bbox(x1, y1, x2, y2, w, h):
    x1 = max(0, min(int(x1), w - 1))
    y1 = max(0, min(int(y1), h - 1))
    x2 = max(0, min(int(x2), w - 1))
    y2 = max(0, min(int(y2), h - 1))
    if x2 <= x1:
        x2 = min(w - 1, x1 + 1)
    if y2 <= y1:
        y2 = min(h - 1, y1 + 1)
    return x1, y1, x2, y2


def crop(frame_bgr, bbox):
    """
    SAFE crop – bbox sai sẽ trả None, KHÔNG BAO GIỜ crash
    """
    if bbox is None:
        return None
    try:
        b = list(bbox)
    except Exception:
        return None
    if len(b) < 4:
        return None

    h, w = frame_bgr.shape[:2]
    x1, y1, x2, y2 = clamp_bbox(b[0], b[1], b[2], b[3], w, h)
    return frame_bgr[y1:y2, x1:x2]


def fallback_find_plate_bboxes(frame_bgr):
    """
    Fallback khi YOLO không chạy.
    Tìm bbox biển số bằng contour (độ chính xác thấp hơn YOLO).
    """
    h, w = frame_bgr.shape[:2]

    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(gray, 100, 200)

    fc = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnts = fc[0] if len(fc) == 2 else fc[1]

    bboxes = []
    for c in cnts:
        x, y, bw, bh = cv2.boundingRect(c)
        if bw * bh < 2000:
            continue
        ar = bw / max(bh, 1)
        if 2.0 <= ar <= 6.5 and bh >= 20:
            pad_x = int(bw * 0.05)
            pad_y = int(bh * 0.15)
            bboxes.append(
                (x - pad_x, y - pad_y, x + bw + pad_x, y + bh + pad_y)
            )

    bboxes = sorted(
        bboxes,
        key=lambda b: (b[2] - b[0]) * (b[3] - b[1]),
        reverse=True
    )[:3]

    out = []
    for b in bboxes:
        out.append(clamp_bbox(b[0], b[1], b[2], b[3], w, h))
    return out


def enhance_plate_for_ocr(plate_bgr):
    """
    Tăng chất lượng ảnh biển số trước khi đưa vào OCR.
    Trả về ảnh GRAY (uint8) đã upscale + tăng tương phản.
    """
    if plate_bgr is None:
        return None

    img = plate_bgr

    # Chuyển sang grayscale
    if len(img.shape) == 3:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Phóng to để chữ rõ hơn cho OCR
    img = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)

    # Giảm nhiễu nhưng giữ biên chữ
    img = cv2.bilateralFilter(img, 11, 75, 75)

    # Tăng tương phản
    img = cv2.equalizeHist(img)

    return img

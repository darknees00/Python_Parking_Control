import os
import time
import cv2
from paddleocr import PaddleOCR
from app.utils.plate_rules import normalize_plate


class PaddlePlateOCR:
    def __init__(self, lang="en"):
        # PaddleOCR 3.x: dùng predict() với file ảnh
        self.ocr = PaddleOCR(lang=lang)
        self.tmp_dir = "debug"
        os.makedirs(self.tmp_dir, exist_ok=True)

    def _prep(self, bgr):
        if bgr is None or getattr(bgr, "size", 0) == 0:
            return None

        # đảm bảo BGR 3 kênh
        if len(bgr.shape) == 2:
            bgr = cv2.cvtColor(bgr, cv2.COLOR_GRAY2BGR)
        elif bgr.shape[2] == 4:
            bgr = cv2.cvtColor(bgr, cv2.COLOR_BGRA2BGR)

        h, w = bgr.shape[:2]

        # upscale cho biển số nhỏ
        scale = 3.0 if max(h, w) < 220 else 2.0
        bgr = cv2.resize(bgr, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        gray = cv2.bilateralFilter(gray, 11, 75, 75)
        gray = cv2.equalizeHist(gray)

        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

    def infer(self, plate_bgr):
        img = self._prep(plate_bgr)
        if img is None:
            return "", 0.0

        # lưu ảnh tạm (bắt buộc với paddleocr 3.x)
        path = os.path.join(self.tmp_dir, f"ocr_{int(time.time()*1000)}.jpg")
        cv2.imwrite(path, img)

        try:
            result = self.ocr.predict(path)
        except Exception:
            return "", 0.0

        best_text, best_conf = "", 0.0

        for item in result or []:
            texts = item.get("rec_texts", []) or item.get("rec_text", [])
            scores = item.get("rec_scores", []) or item.get("rec_score", [])
            for txt, conf in zip(texts, scores):
                try:
                    conf = float(conf)
                except Exception:
                    continue
                if conf > best_conf and isinstance(txt, str):
                    best_text, best_conf = txt, conf

        return normalize_plate(best_text), best_conf

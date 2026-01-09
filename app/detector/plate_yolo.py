from dataclasses import dataclass
from typing import List, Tuple
import os

from app.utils.config import USE_YOLO, YOLO_MODEL_PATH
from app.detector.preprocess import fallback_find_plate_bboxes

@dataclass
class PlateDet:
    bbox: Tuple[int, int, int, int]  # x1,y1,x2,y2
    conf: float

class PlateDetector:
    def __init__(self):
        self.use_yolo = USE_YOLO and os.path.exists(YOLO_MODEL_PATH)
        self.model = None

        if self.use_yolo:
            try:
                from ultralytics import YOLO
                self.model = YOLO(YOLO_MODEL_PATH)
            except Exception:
                self.use_yolo = False
                self.model = None

    def detect(self, frame_bgr) -> List[PlateDet]:
        if self.use_yolo and self.model is not None:
            return self._detect_yolo(frame_bgr)
        # fallback
        bboxes = fallback_find_plate_bboxes(frame_bgr)
        return [PlateDet(bbox=b, conf=0.3) for b in bboxes]

    def _detect_yolo(self, frame_bgr) -> List[PlateDet]:
        # ultralytics YOLO inference
        results = self.model.predict(frame_bgr, verbose=False)
        dets: List[PlateDet] = []
        if not results:
            return dets

        r0 = results[0]
        if r0.boxes is None:
            return dets

        for b in r0.boxes:
            conf = float(b.conf[0].item())
            x1, y1, x2, y2 = b.xyxy[0].tolist()
            dets.append(PlateDet(bbox=(int(x1), int(y1), int(x2), int(y2)), conf=conf))

        dets.sort(key=lambda d: d.conf, reverse=True)
        return dets[:3]

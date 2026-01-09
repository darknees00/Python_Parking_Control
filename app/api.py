import time
import numpy as np
import cv2
import traceback
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.utils import config
from app.detector.plate_yolo import PlateDetector
from app.detector.preprocess import crop
from app.ocr.paddle_ocr import PaddlePlateOCR
from app.tracker.plate_vote import PlateVoter

print("RUNNING api.py (compact)")

app = FastAPI(title="ANPR Python Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

detector = PlateDetector()
ocr = PaddlePlateOCR(lang=config.OCR_LANG)

voter = PlateVoter(
    window=config.VOTE_WINDOW,
    confirm_hits=config.CONFIRM_HITS,
    dedup_seconds=config.DEDUP_SECONDS,
)


def _bytes_to_bgr(image_bytes: bytes):
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    return cv2.imdecode(arr, cv2.IMREAD_COLOR)


def _safe_bbox(bbox, w, h):
    if bbox is None:
        return None
    try:
        x1, y1, x2, y2 = map(int, list(bbox)[:4])
    except Exception:
        return None
    if x2 <= x1 or y2 <= y1:
        return None

    x1 = max(0, min(x1, w - 1))
    y1 = max(0, min(y1, h - 1))
    x2 = max(0, min(x2, w))
    y2 = max(0, min(y2, h))

    if x2 - x1 < 10 or y2 - y1 < 10:
        return None

    return (x1, y1, x2, y2)


@app.post("/alpr/frame")
async def alpr_frame(
    file: UploadFile = File(...),
    cameraId: str = "cam1",
    useVote: bool = False,
):
    try:
        data = await file.read()
        frame = _bytes_to_bgr(data)
        if frame is None:
            raise HTTPException(status_code=400, detail="Invalid image")

        h, w = frame.shape[:2]
        dets = detector.detect(frame)

        best_plate = ""
        best_conf = 0.0

        # chạy OCR trên các bbox detect được
        for det in dets:
            bbox = _safe_bbox(getattr(det, "bbox", None), w, h)
            if not bbox:
                continue

            plate_img = crop(frame, bbox)
            if plate_img is None or plate_img.size == 0:
                continue

            text, conf = ocr.infer(plate_img)
            conf = float(conf or 0.0)

            if text and conf > best_conf:
                best_plate, best_conf = text, conf

            # vote dùng text (nếu bật)
            if useVote and text:
                voter.push(text)

        # nếu bật vote, ưu tiên kết quả vote khi đủ hits
        if useVote:
            voted_text, hits = voter.best()
            if voted_text and hits >= config.CONFIRM_HITS and voter.can_send(voted_text):
                best_plate = voted_text
                # best_conf: nếu không có conf tương ứng thì giữ conf tốt nhất trong frame
                best_conf = float(best_conf)

        return {
            "ok": True,
            "cameraId": cameraId,
            "capturedAt": int(time.time() * 1000),
            "plate": best_plate or None,
            "confidence": float(best_conf) if best_plate else 0.0,
        }

    except HTTPException:
        raise
    except Exception as e:
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

# import time
# import cv2

# from app.utils import config
# from app.utils.http_client import post_check
# from app.utils.plate_rules import looks_like_plate, guess_country  # guess_country không dùng nữa (có thể xoá)
# from app.detector.plate_yolo import PlateDetector
# from app.detector.preprocess import crop
# from app.ocr.paddle_ocr import PaddlePlateOCR
# from app.tracker.plate_vote import PlateVoter


# def _resize_keep_ratio(img, target_w: int):
#     if not target_w:
#         return img
#     h, w = img.shape[:2]
#     if w <= target_w:
#         return img
#     scale = target_w / w
#     nh = int(h * scale)
#     return cv2.resize(img, (target_w, nh))


# def main():
#     cap = cv2.VideoCapture(config.CAMERA_URL)
#     if not cap.isOpened():
#         raise RuntimeError(f"Cannot open camera/stream: {config.CAMERA_URL}")

#     detector = PlateDetector()
#     ocr = PaddlePlateOCR(lang=config.OCR_LANG, use_angle_cls=config.OCR_USE_ANGLE_CLS)
#     voter = PlateVoter(
#         window=config.VOTE_WINDOW,
#         confirm_hits=config.CONFIRM_HITS,
#         dedup_seconds=config.DEDUP_SECONDS,
#     )

#     frame_idx = 0
#     last_ok_frame_ts = time.time()

#     while True:
#         ok, frame = cap.read()
#         if not ok:
#             # RTSP hay rớt: thử reconnect nhẹ
#             if time.time() - last_ok_frame_ts > 2:
#                 cap.release()
#                 time.sleep(0.5)
#                 cap = cv2.VideoCapture(config.CAMERA_URL)
#             time.sleep(0.05)
#             continue

#         last_ok_frame_ts = time.time()
#         frame = _resize_keep_ratio(frame, config.RESIZE_WIDTH)
#         frame_idx += 1

#         if frame_idx % config.PROCESS_EVERY != 0:
#             if config.SHOW_PREVIEW:
#                 cv2.imshow("ANPR Preview", frame)
#                 if cv2.waitKey(1) & 0xFF == ord("q"):
#                     break
#             continue

#         dets = detector.detect(frame)

#         # vẽ bbox preview
#         preview = frame.copy()

#         for det in dets:
#             plate_img = crop(frame, det.bbox)
#             text, conf = ocr.infer(plate_img)

#             if text and conf >= config.MIN_OCR_CONF and looks_like_plate(text):
#                 voter.push(text)

#                 best_text, hits = voter.best()
#                 if best_text and hits >= config.CONFIRM_HITS and voter.can_send(best_text):
#                     # ===== gửi lên Backend /check =====
#                     payload = {
#                         "plate": best_text,
#                         "source": f"CAM:{config.CAMERA_ID}",  # hoặc "OCR"
#                         "confidence": float(conf),
#                         # "imageUrl": None,  # optional
#                     }

#                     sent_ok = post_check(payload, timeout_sec=3)
#                     print("CONFIRMED:", payload, "=>", sent_ok)

#             # draw bbox + text
#             x1, y1, x2, y2 = det.bbox
#             cv2.rectangle(preview, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             if text:
#                 cv2.putText(
#                     preview,
#                     f"{text} {conf:.2f}",
#                     (x1, max(0, y1 - 8)),
#                     cv2.FONT_HERSHEY_SIMPLEX,
#                     0.7,
#                     (0, 255, 0),
#                     2,
#                 )

#         if config.SHOW_PREVIEW:
#             cv2.imshow("ANPR Preview", preview)
#             if cv2.waitKey(1) & 0xFF == ord("q"):
#                 break

#     cap.release()
#     cv2.destroyAllWindows()

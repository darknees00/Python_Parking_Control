from pathlib import Path

# ===== Camera =====
# Webcam: 0, 1, 2...
# RTSP: "rtsp://user:pass@ip:554/stream"
CAMERA_URL = 0
CAMERA_ID = "cam-01"

# ===== NestJS endpoint nhận event =====
NEST_EVENT_URL = "http://127.0.0.1:4000/alpr/event"

# ===== Performance =====
PROCESS_EVERY = 3          # xử lý 1/3 frame
RESIZE_WIDTH = 1280        # resize frame để ổn định tốc độ (None để bỏ)
SHOW_PREVIEW = True        # bật cửa sổ preview (Windows ok)

# ===== Confirm/Vote =====
VOTE_WINDOW = 12           # cửa sổ vote
CONFIRM_HITS = 4           # cần xuất hiện >=4 lần mới confirm
MIN_OCR_CONF = 0.65        # ngưỡng OCR
DEDUP_SECONDS = 10         # cùng biển số/camera chỉ gửi lại sau N giây

# ===== YOLO Plate Detector =====
BASE_DIR = Path(__file__).resolve().parents[2]  # .../Python_Parking_Control
YOLO_MODEL_PATH = str(BASE_DIR / "models" / "yolo_plate.pt")
USE_YOLO = True            # True: ưu tiên YOLO; False: dùng fallback OpenCV

# ===== OCR =====
OCR_LANG = "en"            # biển số chủ yếu A-Z0-9 -> "en"
OCR_USE_ANGLE_CLS = True

# ===== Backend API =====
API_BASE = "http://127.0.0.1:4000"
AUTH_LOGIN_URL = f"{API_BASE}/auth/login"
CHECK_URL = f"{API_BASE}/check"

API_USERNAME = "admin"
API_PASSWORD = "123456"

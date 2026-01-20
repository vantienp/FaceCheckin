import cv2
import os
import sys
import time
from datetime import datetime

# =========================
# CONFIG
# =========================
RTSP_URL = "rtsp://admin:L2A52EE8@192.168.110.23:554/cam/realmonitor?channel=1&subtype=0"
OUTPUT_DIR = "../rtsp_output"
FPS = 20.0
RECORD_DURATION = 10  # seconds

# =========================
# PREPARE OUTPUT DIR
# =========================
os.makedirs(OUTPUT_DIR, exist_ok=True)

# =========================
# CONNECT RTSP
# =========================
print("[INFO] Connecting to RTSP stream...")
cap = cv2.VideoCapture(RTSP_URL)

if not cap.isOpened():
    print("[ERROR] Cannot open RTSP stream")
    sys.exit(1)

ret, frame = cap.read()
if not ret:
    print("[ERROR] RTSP opened but cannot read frame")
    cap.release()
    sys.exit(1)

print("[OK] RTSP stream is available")

# =========================
# VIDEO WRITER SETUP
# =========================
height, width, _ = frame.shape

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_path = os.path.join(
    OUTPUT_DIR,
    f"imou_record_{timestamp}.mp4"
)

fourcc = cv2.VideoWriter_fourcc(*"mp4v")
writer = cv2.VideoWriter(
    output_path,
    fourcc,
    FPS,
    (width, height)
)

print(f"[INFO] Recording for {RECORD_DURATION} seconds...")

# =========================
# RECORD LOOP (TIME-BASED)
# =========================
start_time = time.time()

while True:
    ret, frame = cap.read()
    if not ret:
        print("[WARNING] Frame lost, skipping...")
        time.sleep(0.05)
        continue

    writer.write(frame)

    if time.time() - start_time >= RECORD_DURATION:
        break

# =========================
# CLEANUP
# =========================
cap.release()
writer.release()

print(f"[OK] Video saved: {output_path}")
print("[INFO] Program finished")

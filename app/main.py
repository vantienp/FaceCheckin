import cv2
import uvicorn
from fastapi import FastAPI, Request, Form
from fastapi.responses import StreamingResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
import threading
import time
import os
import sys

# Add root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.capture.camera_service import CameraService
from app.pipeline.face_pipeline import FacePipeline
from app.storage.sqlite_db import SQLiteDB
from app.storage.employee_repo import EmployeeRepository
from app.storage.checkin_repo import CheckinRepository
from app.recognition.faiss_db import FaissDB
from app.recognition.matcher import Matcher
from app.services.enrollment_service import EnrollmentService
from app.services.checkin_service import CheckinService
from app.services.anti_spam import AntiSpamService
from app.core.logger import get_logger
from app.utils.image_ops import draw_corner_rect

logger = get_logger("WebAPI")
app = FastAPI(title="Internal Face Checkin System")

# Ensure static/templates dirs
templates = Jinja2Templates(directory="app/ui/templates")

# Global Components
camera = CameraService()
db = SQLiteDB()
emp_repo = EmployeeRepository(db)
checkin_repo = CheckinRepository(db)
faiss_db = FaissDB()
matcher = Matcher(faiss_db)
pipeline = FacePipeline()
anti_spam = AntiSpamService(checkin_repo)

enroll_service = EnrollmentService(pipeline, matcher, emp_repo)
checkin_service = CheckinService(pipeline, matcher, checkin_repo, emp_repo, anti_spam)

# Global state for UI feedback
last_result = {"status": "WAITING", "name": "None", "score": 0.0}

@app.on_event("startup")
def startup_event():
    camera.start()

@app.on_event("shutdown")
def shutdown_event():
    logger.info("Shutting down WebAPI...")
    camera.stop()
    # Explicitly clear resources
    if hasattr(pipeline, 'detector'):
        del pipeline.detector
    db.close()
    logger.info("WebAPI shutdown complete.")

def gen_frames():
    global last_result
    last_process_time = 0
    process_interval = 0.5  # seconds between checkin checks (reduced for better responsiveness)

    while True:
        try:
            frame = camera.read()
            if frame is None:
                time.sleep(0.01)
                continue
                
            # 1. Fast path: Face detection for UI corner frame (Smooth FPS)
            # Use try-except inside to prevent one frame error from killing the generator
            faces = []
            try:
                faces = pipeline.detector.detect(frame)
                for face in faces:
                    draw_corner_rect(frame, face.bbox)
            except Exception as e:
                logger.error(f"Detection error: {e}")

            # 2. Slow path: Full AI processing for checkin (Cooldown + Reusing faces)
            current_time = time.time()
            if faces and (current_time - last_process_time > process_interval):
                try:
                    # Pass pre-detected faces to avoid running detection again inside process_frame
                    result = checkin_service.process_frame(frame, detection_result=faces)
                    if result:
                        last_result = result
                        last_process_time = current_time
                        if result.get("status") == "FAILED" and "reason" in result:
                            logger.warning(f"Check-in attempt failed: {result['reason']}")
                except Exception as e:
                    logger.error(f"Full AI processing error: {e}")
                    last_result = {"status": "FAILED", "reason": "Processing Error"}

            ret, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                   
        except Exception as e:
            logger.error(f"Critical error in gen_frames: {e}")
            time.sleep(0.1) # Cool down on critical error
            continue

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/video_feed")
async def video_feed():
    return StreamingResponse(gen_frames(), media_type="multipart/x-mixed-replace; boundary=frame")

@app.get("/status")
async def get_status():
    return last_result

@app.get("/history")
async def get_history(limit: int = 5):
    return checkin_repo.get_history(limit=limit)

@app.post("/enroll")
async def enroll(employee_id: str = Form(...), name: str = Form(...), department: str = Form(None)):
    logger.info(f"Enrollment request for {employee_id} - {name}")
    # Capture 5 frames
    frames = []
    for _ in range(10): 
        f = camera.read()
        if f is not None: frames.append(f)
        time.sleep(0.2)
    
    success = enroll_service.enroll(employee_id, name, frames, department)
    return {"status": "SUCCESS" if success else "FAILED"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

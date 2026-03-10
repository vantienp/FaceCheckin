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
    camera.stop()
    db.close()

def gen_frames():
    global last_result
    while True:
        frame = camera.read()
        if frame is None:
            time.sleep(0.01)
            continue
            
        # Process for checkin automatically
        result = checkin_service.process_frame(frame)
        if result:
            last_result = result
            # Draw on frame
            if "bbox" in result:
                x1, y1, x2, y2 = map(int, result["bbox"])
                color = (0, 255, 0) if result["status"] == "SUCCESS" else (0, 0, 255)
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                label = f"{result.get('name', 'Unknown')} ({result.get('score', 0):.2f})"
                cv2.putText(frame, label, (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/video_feed")
async def video_feed():
    return StreamingResponse(gen_frames(), media_type="multipart/x-mixed-replace; boundary=frame")

@app.get("/status")
async def get_status():
    return last_result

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

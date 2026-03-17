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
from app.vision.face_guide import FaceGuide
from app.vision.face_selector import select_largest_face
from app.storage.sqlite_db import SQLiteDB
from app.storage.employee_repo import EmployeeRepository
from app.storage.checkin_repo import CheckinRepository
from app.recognition.faiss_db import FaissDB
from app.recognition.matcher import Matcher
from app.services.enrollment_service import EnrollmentService
from app.services.checkin_service import CheckinService
from app.services.anti_spam import AntiSpamService
from app.core.logger import get_logger
from app.utils.image_ops import draw_corner_rect, draw_face_guide, draw_feedback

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
face_guide = FaceGuide()
anti_spam = AntiSpamService(checkin_repo)

enroll_service = EnrollmentService(pipeline, matcher, emp_repo)
checkin_service = CheckinService(pipeline, matcher, checkin_repo, emp_repo, anti_spam)

# Global state for UI feedback
last_result = {"status": "WAITING", "name": "None", "score": 0.0, "guide_status": "NO_FACE"}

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
    process_interval = 0.5  # seconds between checkin checks

    while True:
        try:
            frame = camera.read()
            if frame is None:
                time.sleep(0.01)
                continue
                
            # 1. Face Guide: Calculate and Draw Guide Box
            guide_box = face_guide.get_visual_guide_box(frame.shape)
            is_valid_pos = False
            status_msg = "NO_FACE"
            
            # 2. Fast path: Face detection for UI corner frame and Guide check
            faces = []
            try:
                faces = pipeline.detector.detect(frame)
                best_face = select_largest_face(faces)
                
                if best_face:
                    status_msg, is_valid_pos = face_guide.validate(best_face, frame.shape)
                    # Draw corner rect for the best face
                    color = (0, 255, 0) if is_valid_pos else (255, 255, 0)
                    draw_corner_rect(frame, best_face.bbox, color=color)
                    
                    if not is_valid_pos:
                        draw_feedback(frame, status_msg.replace("_", " "))
                
                # Update global status for UI feedback
                last_result["guide_status"] = status_msg
                
            except Exception as e:
                logger.error(f"Detection error: {e}")

            # 3. Draw the Face Guide overlay
            draw_face_guide(frame, guide_box, is_valid=is_valid_pos)

            # 4. Slow path: Full AI processing (ONLY if face is valid in guide box)
            current_time = time.time()
            if is_valid_pos and (current_time - last_process_time > process_interval):
                try:
                    # Pass pre-detected face to avoid running detection again
                    result = checkin_service.process_frame(frame, detection_result=[best_face])
                    if result:
                        # Merge check-in result with guide status
                        last_result.update(result)
                        last_process_time = current_time
                except Exception as e:
                    logger.error(f"Full AI processing error: {e}")
                    last_result.update({"status": "FAILED", "reason": "Processing Error"})

            ret, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                   
        except Exception as e:
            logger.error(f"Critical error in gen_frames: {e}")
            time.sleep(0.1)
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

@app.post("/enroll/capture")
async def enroll_capture(employee_id: str = Form(...), pose: str = Form(...)):
    """
    Capture a single pose for an employee enrollment session.
    """
    logger.info(f"Capture request: {employee_id} - Pose: {pose}")
    frame = camera.read()
    if frame is None:
        return {"status": "FAILED", "reason": "Camera not ready"}
        
    embedding = enroll_service.capture_pose(frame)
    if embedding is None:
        return {"status": "FAILED", "reason": "No valid face in guide box"}
        
    # Store in temporary dict
    if employee_id not in enroll_service._temp_enrollments:
        enroll_service._temp_enrollments[employee_id] = []
    
    # In a real system, we'd store by pose name, but here we just append up to 5
    enroll_service._temp_enrollments[employee_id].append(embedding)
    
    return {
        "status": "SUCCESS", 
        "count": len(enroll_service._temp_enrollments[employee_id]),
        "pose": pose
    }

@app.post("/enroll/finalize")
async def enroll_finalize(employee_id: str = Form(...), name: str = Form(...), department: str = Form(None)):
    """
    Finalize enrollment with all captured poses.
    """
    logger.info(f"Finalizing enrollment: {employee_id} - {name}")
    
    embeddings = enroll_service._temp_enrollments.get(employee_id, [])
    if not embeddings:
        return {"status": "FAILED", "reason": "No poses captured"}
        
    success = enroll_service.enroll(employee_id, name, embeddings, department)
    
    # Cleanup
    if success and employee_id in enroll_service._temp_enrollments:
        del enroll_service._temp_enrollments[employee_id]
        
    return {"status": "SUCCESS" if success else "FAILED"}

@app.post("/enroll/reset")
async def enroll_reset(employee_id: str = Form(...)):
    """Reset temporary enrollment data for an employee."""
    if employee_id in enroll_service._temp_enrollments:
        del enroll_service._temp_enrollments[employee_id]
    return {"status": "SUCCESS"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

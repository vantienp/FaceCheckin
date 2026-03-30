import cv2
import time
import os
import numpy as np
from app.storage.sqlite_db import SQLiteDB
from app.storage.employee_repo import EmployeeRepository
from app.storage.checkin_repo import CheckinRepository
from app.recognition.faiss_db import FaissDB
from app.recognition.matcher import Matcher
from app.pipeline.face_pipeline import FacePipeline
from app.services.enrollment_service import EnrollmentService
from app.services.checkin_service import CheckinService
from app.services.anti_spam import AntiSpamService
from app.capture.camera_service import CameraService

def test_business_flow():
    print("Initializing components for Business Flow Test...")
    # Clean up test data
    db_path = "data/test_business.db"
    faiss_path = "data/test_faiss.index"
    id_map_path = "data/test_id_map.pkl"
    for p in [db_path, faiss_path, id_map_path]:
        if os.path.exists(p): os.remove(p)

    db = SQLiteDB(db_path)
    emp_repo = EmployeeRepository(db)
    checkin_repo = CheckinRepository(db)
    faiss_db = FaissDB(faiss_path, id_map_path)
    matcher = Matcher(faiss_db)
    pipeline = FacePipeline()
    anti_spam = AntiSpamService(checkin_repo)
    
    enroll_service = EnrollmentService(pipeline, matcher, emp_repo)
    checkin_service = CheckinService(pipeline, matcher, checkin_repo, emp_repo, anti_spam)
    
    camera = CameraService()
    camera.start()
    time.sleep(1)

    try:
        # 1. Test Enrollment
        print("\n--- Phase 1: Enrollment ---")
        print("Capturing 5 frames for enrollment...")
        embeddings = []
        for i in range(5):
            f = camera.read()
            if f is not None:
                emb = enroll_service.capture_pose(f)
                if emb is not None:
                    embeddings.append(emb)
            time.sleep(0.3)
            
        if len(embeddings) < 1:
            print("Enrollment: FAILED (No embeddings captured)")
            return
            
        success = enroll_service.enroll("EMP_TEST", "Test User", embeddings, "AI Dept")
        if not success:
            print("Enrollment: FAILED")
            return
        print("Enrollment: PASSED")

        # 2. Test Checkin
        print("\n--- Phase 2: Checkin ---")
        time.sleep(1) # Small delay
        frame = camera.read()
        result = checkin_service.process_frame(frame)
        print(f"Checkin Result: {result}")
        if result and result["status"] == "SUCCESS" and result["employee_id"] == "EMP_TEST":
            print("Checkin: PASSED")
        else:
            print(f"Checkin: FAILED (Result: {result})")
            return

        # 3. Test Anti-Spam
        print("\n--- Phase 3: Anti-Spam ---")
        result = checkin_service.process_frame(frame)
        print(f"Spam Result: {result}")
        if result and result["status"] == "SPAM":
            print("Anti-Spam: PASSED")
        else:
            print(f"Anti-Spam: FAILED (Result: {result})")
            return

        print("\n--- All Business Flow tests PASSED ---")

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        camera.stop()
        db.close()
        print("Test completed.")

if __name__ == "__main__":
    test_business_flow()

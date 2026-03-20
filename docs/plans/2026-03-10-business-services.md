# Business Services Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Triển khai các dịch vụ nghiệp vụ cốt lõi: Đăng ký nhân viên (Enrollment), Điểm danh (Checkin), và Chống spam (Anti-spam).

**Architecture:** Sử dụng Service Layer để đóng gói logic nghiệp vụ. 
- `EnrollmentService` kết nối Pipeline, FAISS và EmployeeRepository.
- `CheckinService` kết nối Pipeline, Matcher và CheckinRepository.
- `AntiSpamService` sử dụng lịch sử từ CheckinRepository để đưa ra quyết định có cho phép điểm danh tiếp hay không.

**Tech Stack:** Python 3.11, `app/pipeline/face_pipeline.py`, `app/recognition/matcher.py`, `app/storage/`.

---

### Task 1: Triển khai AntiSpamService

**Files:**
- Create: `app/services/anti_spam.py`

**Step 1: Viết mã nguồn AntiSpamService**

```python
from datetime import datetime, timedelta
from app.storage.checkin_repo import CheckinRepository
from app.configs.setting import settings
from app.core.logger import get_logger

logger = get_logger("AntiSpamService")

class AntiSpamService:
    def __init__(self, checkin_repo: CheckinRepository):
        self.repo = checkin_repo
        self.interval = settings.get("checkin", "anti_spam_seconds", default=60)

    def is_spam(self, employee_id: str) -> bool:
        """
        Check if the employee has checked in recently.
        """
        history = self.repo.get_history(employee_id, limit=1)
        if not history:
            return False
            
        last_checkin_str = history[0]["timestamp"]
        # SQLite default format: YYYY-MM-DD HH:MM:SS
        last_checkin = datetime.strptime(last_checkin_str, "%Y-%m-%d %H:%M:%S")
        
        # Check if last checkin was within the interval
        if datetime.now() - last_checkin < timedelta(seconds=self.interval):
            logger.info(f"Spam detected for {employee_id}. Last checkin: {last_checkin_str}")
            return True
            
        return False
```

**Step 2: Commit**

```bash
git add app/services/anti_spam.py
git commit -m "feat(services): add AntiSpamService"
```

---

### Task 2: Triển khai EnrollmentService

**Files:**
- Create: `app/services/enrollment_service.py`

**Step 1: Viết mã nguồn EnrollmentService**

```python
import numpy as np
from typing import List, Optional
from app.pipeline.face_pipeline import FacePipeline
from app.recognition.matcher import Matcher
from app.storage.employee_repo import EmployeeRepository
from app.core.logger import get_logger

logger = get_logger("EnrollmentService")

class EnrollmentService:
    def __init__(self, pipeline: FacePipeline, matcher: Matcher, employee_repo: EmployeeRepository):
        self.pipeline = pipeline
        self.matcher = matcher
        self.employee_repo = employee_repo

    def enroll(self, employee_id: str, name: str, frames: List[np.ndarray], department: str = None) -> bool:
        """
        Enroll a new employee using multiple frames to ensure quality.
        """
        embeddings = []
        for frame in frames:
            results = self.pipeline.process(frame, only_best=True)
            if results and results[0].liveness and results[0].embedding is not None:
                embeddings.append(results[0].embedding)
        
        if not embeddings:
            logger.error(f"Enrollment failed for {employee_id}: No valid face detected in provided frames.")
            return False
            
        # Average embeddings for more robust representation
        final_embedding = np.mean(embeddings, axis=0)
        final_embedding = final_embedding / np.linalg.norm(final_embedding) # Re-normalize
        
        # 1. Add to SQLite
        if not self.employee_repo.add_employee(employee_id, name, department):
            logger.error(f"Enrollment failed for {employee_id}: Failed to save to database (possible duplicate ID).")
            return False
            
        # 2. Add to FAISS
        self.matcher.add_employee(employee_id, final_embedding)
        
        logger.info(f"Enrollment successful for {employee_id} ({name})")
        return True
```

**Step 2: Commit**

```bash
git add app/services/enrollment_service.py
git commit -m "feat(services): add EnrollmentService"
```

---

### Task 3: Triển khai CheckinService

**Files:**
- Create: `app/services/checkin_service.py`

**Step 1: Viết mã nguồn CheckinService**

```python
import numpy as np
from typing import Optional, Dict
from app.pipeline.face_pipeline import FacePipeline
from app.recognition.matcher import Matcher
from app.storage.checkin_repo import CheckinRepository
from app.storage.employee_repo import EmployeeRepository
from app.services.anti_spam import AntiSpamService
from app.core.logger import get_logger

logger = get_logger("CheckinService")

class CheckinService:
    def __init__(self, 
                 pipeline: FacePipeline, 
                 matcher: Matcher, 
                 checkin_repo: CheckinRepository,
                 employee_repo: EmployeeRepository,
                 anti_spam: AntiSpamService):
        self.pipeline = pipeline
        self.matcher = matcher
        self.checkin_repo = checkin_repo
        self.employee_repo = employee_repo
        self.anti_spam = anti_spam

    def process_frame(self, frame: np.ndarray) -> Optional[Dict]:
        """
        Process a single frame for check-in.
        """
        results = self.pipeline.process(frame, only_best=True)
        if not results:
            return None
            
        res = results[0]
        if not res.liveness or res.embedding is None:
            return {"status": "FAILED", "reason": "Liveness check failed or no face"}
            
        # Match against FAISS
        employee_id, score = self.matcher.match(res.embedding)
        
        if employee_id:
            # Check Anti-Spam
            if self.anti_spam.is_spam(employee_id):
                return {"status": "SPAM", "employee_id": employee_id}
            
            # Log to SQLite
            self.checkin_repo.log_checkin(employee_id, score, "SUCCESS")
            
            # Get employee info
            emp_info = self.employee_repo.get_employee(employee_id)
            return {
                "status": "SUCCESS",
                "employee_id": employee_id,
                "name": emp_info["name"] if emp_info else "Unknown",
                "score": score
            }
        else:
            return {"status": "UNRECOGNIZED", "score": score}
```

**Step 2: Commit**

```bash
git add app/services/checkin_service.py
git commit -m "feat(services): add CheckinService"
```

---

### Task 4: Xác minh (Verification)

**Files:**
- Create: `test_business.py`

**Step 1: Viết script test tích hợp toàn bộ hệ thống**

```python
import cv2
import time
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
        frames = []
        for _ in range(5):
            f = camera.read()
            if f is not None: frames.append(f)
            time.sleep(0.2)
            
        success = enroll_service.enroll("EMP_TEST", "Test User", frames, "AI Dept")
        assert success == True
        print("Enrollment: PASSED")

        # 2. Test Checkin
        print("\n--- Phase 2: Checkin ---")
        frame = camera.read()
        result = checkin_service.process_frame(frame)
        print(f"Checkin Result: {result}")
        assert result["status"] == "SUCCESS"
        assert result["employee_id"] == "EMP_TEST"
        print("Checkin: PASSED")

        # 3. Test Anti-Spam
        print("\n--- Phase 3: Anti-Spam ---")
        result = checkin_service.process_frame(frame)
        print(f"Spam Result: {result}")
        assert result["status"] == "SPAM"
        print("Anti-Spam: PASSED")

    finally:
        camera.stop()
        db.close()
        print("\nAll Business Flow tests PASSED.")

import os
if __name__ == "__main__":
    test_business_flow()
```

**Step 2: Chạy test và xác minh**

Run: `python test_business.py`
Expected: Luồng đăng ký, điểm danh và chống spam hoạt động chính xác.

**Step 3: Commit**

```bash
git add test_business.py
git commit -m "test(services): add integration test for business flow"
```

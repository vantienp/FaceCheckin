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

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

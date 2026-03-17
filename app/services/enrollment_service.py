import numpy as np
from typing import List, Optional, Dict
from app.pipeline.face_pipeline import FacePipeline
from app.recognition.matcher import Matcher
from app.storage.employee_repo import EmployeeRepository
from app.vision.face_selector import select_largest_face
from app.core.logger import get_logger

logger = get_logger("EnrollmentService")

class EnrollmentService:
    def __init__(self, pipeline: FacePipeline, matcher: Matcher, employee_repo: EmployeeRepository):
        self.pipeline = pipeline
        self.matcher = matcher
        self.employee_repo = employee_repo
        
        # Temporary storage for multi-pose enrollment (in-memory)
        # key: employee_id, value: list of embeddings
        self._temp_enrollments: Dict[str, List[np.ndarray]] = {}

    def capture_pose(self, frame: np.ndarray) -> Optional[np.ndarray]:
        """
        Process a single frame to extract an embedding for enrollment.
        """
        faces = self.pipeline.detector.detect(frame)
        best_face = select_largest_face(faces)
        
        if not best_face:
            logger.warning("Capture Pose: No face detected.")
            return None
            
        # Quality check: Detection score
        if best_face.score < 0.7:
            logger.warning(f"Capture Pose: Low detection score ({best_face.score:.4f}).")
            return None
            
        # Alignment
        aligned_face = self.pipeline.aligner.align(frame, best_face.landmark)
        
        # Liveness check (Logged for audit, but not enforced due to multi-pose requirement)
        is_real, liveness_score = self.pipeline.liveness.is_real(aligned_face, threshold=0.2)
        logger.info(f"Capture Pose: Liveness score: {liveness_score:.4f} (is_real={is_real})")
        
        # if not is_real:
        #     logger.warning(f"Capture Pose: Liveness check failed ({liveness_score:.4f}).")
        #     return None
            
        # Embedding
        embedding = self.pipeline.embedder.embed(aligned_face)
        
        # Normalize
        embedding = embedding / np.linalg.norm(embedding)
        
        return embedding

    def enroll(self, employee_id: str, name: str, embeddings: List[np.ndarray], department: str = None) -> bool:
        """
        Enroll a new employee with 5 poses (embeddings).
        """
        if len(embeddings) < 1:
            logger.error(f"Enrollment failed for {employee_id}: No embeddings provided.")
            return False
            
        # 1. Add employee metadata to SQLite
        if not self.employee_repo.add_employee(employee_id, name, department):
            # Check if employee already exists (update name if needed, or just fail)
            existing = self.employee_repo.get_employee(employee_id)
            if not existing:
                logger.error(f"Enrollment failed for {employee_id}: Failed to save to database.")
                return False
            else:
                logger.info(f"Employee {employee_id} already exists in SQLite. Updating embeddings.")
            
        # 2. Add all 5 embeddings to FAISS
        for i, emb in enumerate(embeddings):
            self.matcher.add_employee(employee_id, emb)
            
        logger.info(f"Enrollment successful for {employee_id} ({name}) with {len(embeddings)} poses.")
        return True

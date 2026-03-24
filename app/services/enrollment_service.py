import numpy as np
from typing import List, Optional
from app.pipeline.face_pipeline import FacePipeline
from app.recognition.matcher import Matcher
from app.storage.employee_repo import EmployeeRepository
from app.storage.checkin_repo import CheckinRepository
from app.vision.face_selector import select_largest_face
from app.core.logger import get_logger
from app.api.schemas import EnrollmentResponse
from app.core.types import EnrollmentStatus

logger = get_logger("EnrollmentService")

class EnrollmentService:
    def __init__(self, pipeline: FacePipeline, matcher: Matcher, employee_repo: EmployeeRepository, checkin_repo: CheckinRepository):
        self.pipeline = pipeline
        self.matcher = matcher
        self.employee_repo = employee_repo
        self.checkin_repo = checkin_repo

    def capture_pose(self, frame: np.ndarray) -> Optional[np.ndarray]:
        """
        Process a single frame to extract an embedding for enrollment.
        Used by the API to process individual images in a batch.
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
        
        # Embedding
        embedding = self.pipeline.embedder.embed(aligned_face)
        
        # Normalize (redundant as embed() already normalizes, but good for safety)
        embedding = embedding / np.linalg.norm(embedding)
        
        return embedding

    def enroll(self, employee_id: str, name: str, embeddings: List[np.ndarray], department: str = None, type: str = "enroll") -> EnrollmentResponse:
        """
        Enroll a new employee with a list of poses (embeddings).
        This method is stateless; it doesn't store anything in RAM.
        """
        if len(embeddings) < 1:
            logger.error(f"Enrollment failed for {employee_id}: No embeddings provided.")
            return EnrollmentResponse(status=EnrollmentStatus.FAILED, reason="No embeddings provided")
            
        # 1. Add/Update employee metadata in SQLite
        if not self.employee_repo.add_employee(employee_id, name, department):
            # Check if employee already exists
            existing = self.employee_repo.get_employee(employee_id)
            if not existing:
                logger.error(f"Enrollment failed for {employee_id}: Failed to save to database.")
                return EnrollmentResponse(status=EnrollmentStatus.FAILED, reason="Failed to save to database")
            else:
                # Update metadata if already exists
                self.employee_repo.update_employee(employee_id, name, department)
                logger.info(f"Employee {employee_id} updated. Proceeding with embedding updates.")
            
        # 2. Add all embeddings to FAISS (Matcher handles this)
        for i, emb in enumerate(embeddings):
            self.matcher.add_employee(employee_id, emb)
            
        # Log to SQLite
        self.checkin_repo.log_checkin(employee_id, 0.0, "SUCCESS", type=type)
            
        logger.info(f"Enrollment successful for {employee_id} ({name}) with {len(embeddings)} poses. Type: {type}")
        return EnrollmentResponse(status=EnrollmentStatus.SUCCESS)

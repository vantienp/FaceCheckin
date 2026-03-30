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
from app.core.config import settings

from app.core.exceptions import StorageError, ValidationError, ImageProcessError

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
        try:
            faces = self.pipeline.detector.detect(frame)
        except Exception as e:
            logger.error(f"Detection failed during capture pose: {e}")
            raise ImageProcessError(f"Detection error: {str(e)}")
            
        best_face = select_largest_face(faces)
        
        if not best_face:
            logger.warning("Capture Pose: No face detected.")
            return None
            
        # Quality check: Detection score
        if best_face.score < settings.detection.conf_threshold:
            logger.warning(f"Capture Pose: Low detection score ({best_face.score:.4f}).")
            return None
            
        # Alignment
        try:
            aligned_face = self.pipeline.aligner.align(frame, best_face.landmark)
            
            # Liveness check (Logged for audit, but not enforced due to multi-pose requirement)
            is_real, liveness_score = self.pipeline.liveness.is_real(aligned_face, threshold=settings.liveness.threshold)
            logger.info(f"Capture Pose: Liveness score: {liveness_score:.4f} (is_real={is_real})")
            
            # Embedding
            embedding = self.pipeline.embedder.embed(aligned_face)
        except Exception as e:
            logger.error(f"Face processing failed during capture pose: {e}")
            raise ImageProcessError(f"Face processing error: {str(e)}")
        
        # Normalize (redundant as embed() already normalizes, but good for safety)
        embedding = embedding / np.linalg.norm(embedding)
        
        return embedding

    def enroll(self, employee_id: str, name: str, embeddings: List[np.ndarray], department: str = None, type: str = "enroll") -> EnrollmentResponse:
        """
        Enroll a new employee with a list of poses (embeddings).
        This method is stateless; it doesn't store anything in RAM.
        """
        if not employee_id or not name:
            raise ValidationError("Employee ID and Name are required for enrollment")

        if len(embeddings) < 1:
            logger.error(f"Enrollment failed for {employee_id}: No embeddings provided.")
            return EnrollmentResponse(status=EnrollmentStatus.FAILED, reason="No embeddings provided")
            
        try:
            # 1. Upsert employee metadata in SQLite
            if not self.employee_repo.upsert_employee(employee_id, name, department):
                logger.error(f"Enrollment failed for {employee_id}: Failed to save to database.")
                raise StorageError(f"Failed to save employee metadata to database for {employee_id}")
                
            # 2. Handle Embeddings (Source of Truth)
            # Clear old embeddings if it's a re-enrollment (Standard behavior for 'enroll' or 're-enroll')
            self.employee_repo.delete_embeddings(employee_id)
            
            # Save new embeddings to SQLite
            for emb in embeddings:
                self.employee_repo.add_embedding(employee_id, emb)
                
            # 3. Sync with FAISS (Matcher)
            # First, remove existing embeddings for this employee in FAISS
            self.matcher.delete_employee(employee_id)
            
            # Then add new ones without saving each time
            for emb in embeddings:
                self.matcher.add_employee(employee_id, emb, save=False)
            
            # Final save for FAISS
            self.matcher.save()
                
            # Log enrollment activity
            self.checkin_repo.log_checkin(employee_id, 0.0, "SUCCESS", type=type, reason="Enrollment completed")
            
        except StorageError:
            raise
        except Exception as e:
            logger.error(f"Unexpected technical error during enrollment for {employee_id}: {e}")
            raise StorageError(f"Technical error during enrollment: {str(e)}")
            
        logger.info(f"Enrollment successful for {employee_id} ({name}) with {len(embeddings)} poses. Type: {type}")
        return EnrollmentResponse(status=EnrollmentStatus.SUCCESS)

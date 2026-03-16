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
        results_list = []
        for frame in frames:
            # We need to manually call embedder if liveness is borderline
            # because pipeline.process skips embedding if liveness=False
            
            # Step 1: Just detect and align first to get raw face
            faces = self.pipeline.detector.detect(frame)
            if not faces: continue
            
            # Take best face in frame
            face = max(faces, key=lambda f: (f.bbox[2]-f.bbox[0])*(f.bbox[3]-f.bbox[1])*f.score)
            aligned_face = self.pipeline.aligner.align(frame, face.landmark)
            
            # Step 2: Check liveness
            is_real, liveness_score = self.pipeline.liveness.is_real(aligned_face)
            
            # Step 3: Extract embedding regardless of liveness (we will filter later)
            embedding = self.pipeline.embedder.embed(aligned_face)
            
            # Add to list for selection
            results_list.append({
                "embedding": embedding,
                "score": face.score,
                "liveness": is_real,
                "liveness_score": liveness_score
            })
            
        # Filter for quality: Score > 0.7 and Liveness > 0.3 (instead of strict 0.5)
        valid_samples = [r for r in results_list if r["score"] > 0.7 and r["liveness_score"] > 0.3]
        
        if not valid_samples:
            # Fallback: if absolutely nothing matches, try just detection score
            valid_samples = [r for r in results_list if r["score"] > 0.7]
            
        if not valid_samples:
            logger.error(f"Enrollment failed for {employee_id}: No faces with score > 0.7 found.")
            return False
            
        # Sort by quality score and take top 5
        valid_samples.sort(key=lambda x: x["score"], reverse=True)
        top_samples = valid_samples[:5]
        top_embeddings = [r["embedding"] for r in top_samples]
        
        # Average embeddings for more robust representation
        final_embedding = np.mean(top_embeddings, axis=0)
        final_embedding = final_embedding / np.linalg.norm(final_embedding) # Re-normalize
        
        best_score = top_samples[0]["score"]
        best_liveness = top_samples[0]["liveness_score"]
        logger.info(f"Enrollment: Averaging {len(top_embeddings)} samples for {employee_id} (Best Score: {best_score:.4f}, Best Liveness: {best_liveness:.4f})")
        
        # 1. Add to SQLite
        if not self.employee_repo.add_employee(employee_id, name, department):
            logger.error(f"Enrollment failed for {employee_id}: Failed to save to database (possible duplicate ID).")
            return False
            
        # 2. Add to FAISS
        self.matcher.add_employee(employee_id, final_embedding)
        
        logger.info(f"Enrollment successful for {employee_id} ({name})")
        return True

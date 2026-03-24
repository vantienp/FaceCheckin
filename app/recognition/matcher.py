from typing import Optional, Tuple
import numpy as np
from app.recognition.faiss_db import FaissDB
from app.core.config import settings
from app.core.logger import get_logger

logger = get_logger("Matcher")

class Matcher:
    """
    High-level matching logic for face recognition.
    Integrates FaissDB with business-level thresholds.
    """
    def __init__(self, db: Optional[FaissDB] = None):
        self.db = db if db is not None else FaissDB()
        self.threshold = settings.recognition.similarity_threshold
        logger.info(f"Matcher initialized with threshold: {self.threshold}")

    def match(self, embedding: np.ndarray) -> Tuple[Optional[str], float]:
        """
        Find the best match for a given embedding.
        :param embedding: Normalized 512D face embedding.
        :return: (employee_id, score) or (None, score)
        """
        results = self.db.search(embedding, top_k=1)
        
        if not results:
            logger.info("Search result: No faces in database.")
            return None, 0.0
            
        employee_id, score = results[0]
        
        # Log every single search result for debugging/tuning
        logger.info(f"Top Match Candidate: {employee_id} | Similarity Score: {score:.4f} (Threshold: {self.threshold})")
        
        if score >= self.threshold:
            logger.info(f"==> MATCH SUCCESS: {employee_id} (Score: {score:.4f})")
            return employee_id, score
        else:
            logger.info(f"==> MATCH FAILED: Best match '{employee_id}' below threshold.")
            return None, score

    def add_employee(self, employee_id: str, embedding: np.ndarray):
        """
        Register a new employee with their embedding.
        """
        self.db.add(employee_id, embedding)
        self.db.save()

    def delete_employee(self, employee_id: str) -> bool:
        """
        Delete all embeddings for a specific employee.
        """
        return self.db.delete(employee_id)

from typing import Optional, Tuple
import numpy as np
from app.recognition.faiss_db import FaissDB
from app.configs.setting import settings
from app.core.logger import get_logger

logger = get_logger("Matcher")

class Matcher:
    """
    High-level matching logic for face recognition.
    Integrates FaissDB with business-level thresholds.
    """
    def __init__(self, db: Optional[FaissDB] = None):
        self.db = db if db is not None else FaissDB()
        self.threshold = settings.get("recognition", "similarity_threshold", default=0.85)
        logger.info(f"Matcher initialized with threshold: {self.threshold}")

    def match(self, embedding: np.ndarray) -> Tuple[Optional[str], float]:
        """
        Find the best match for a given embedding.
        :param embedding: Normalized 512D face embedding.
        :return: (employee_id, score) or (None, score)
        """
        results = self.db.search(embedding, top_k=1)
        
        if not results:
            return None, 0.0
            
        employee_id, score = results[0]
        
        if score >= self.threshold:
            logger.info(f"Match found: {employee_id} (Score: {score:.4f})")
            return employee_id, score
        else:
            logger.debug(f"No match found. Best: {employee_id} (Score: {score:.4f} < {self.threshold})")
            return None, score

    def add_employee(self, employee_id: str, embedding: np.ndarray):
        """
        Register a new employee with their embedding.
        """
        self.db.add(employee_id, embedding)
        self.db.save()

import os
import faiss
import numpy as np
import pickle
from typing import List, Tuple, Optional
from app.core.logger import get_logger
from app.core.config import settings

logger = get_logger("FaissDB")

class FaissDB:
    """
    Wrapper for FAISS vector index with Employee ID mapping.
    Uses IndexFlatIP for Cosine Similarity (requires normalized embeddings).
    """
    def __init__(self, index_path: str = None, id_map_path: str = None):
        self.index_path = index_path if index_path is not None else settings.storage.faiss_index
        self.id_map_path = id_map_path if id_map_path is not None else settings.storage.id_map_path
        self.dimension = 512 # ArcFace/MobileFaceNet standard
        
        # Mapping: FAISS sequential index -> Employee ID (str/int)
        self.id_map = []
        
        # Initialize or Load Index
        if os.path.exists(self.index_path) and os.path.exists(self.id_map_path):
            self.load()
        else:
            logger.info("Initializing new FAISS index.")
            self.index = faiss.IndexFlatIP(self.dimension)
            os.makedirs(os.path.dirname(self.index_path), exist_ok=True)

    def add(self, employee_id: str, embedding: np.ndarray):
        """
        Add a normalized embedding for an employee.
        """
        if embedding.shape[0] != self.dimension:
            raise ValueError(f"Embedding dimension mismatch: {embedding.shape[0]} != {self.dimension}")
            
        # FAISS expects float32
        emb_f32 = embedding.astype('float32').reshape(1, -1)
        
        # Add to index
        self.index.add(emb_f32)
        
        # Add to mapping
        self.id_map.append(employee_id)
        
        logger.info(f"Added embedding for employee: {employee_id}. Total count: {len(self.id_map)}")

    def search(self, embedding: np.ndarray, top_k: int = 1) -> List[Tuple[str, float]]:
        """
        Search for top_k closest matches.
        Returns: List of (employee_id, score)
        """
        if self.index.ntotal == 0:
            return []
            
        emb_f32 = embedding.astype('float32').reshape(1, -1)
        scores, indices = self.index.search(emb_f32, top_k)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1 or idx >= len(self.id_map):
                continue
            results.append((self.id_map[idx], float(score)))
            
        return results

    def save(self):
        """Persist index and mapping to disk."""
        faiss.write_index(self.index, self.index_path)
        with open(self.id_map_path, 'wb') as f:
            pickle.dump(self.id_map, f)
        logger.info(f"Saved FAISS index and ID map to {self.index_path}")

    def load(self):
        """Load index and mapping from disk."""
        self.index = faiss.read_index(self.index_path)
        with open(self.id_map_path, 'rb') as f:
            self.id_map = pickle.load(f)
        logger.info(f"Loaded FAISS index from disk. Total records: {self.index.ntotal}")

    def clear(self):
        """Clear all data from index and mapping."""
        self.index = faiss.IndexFlatIP(self.dimension)
        self.id_map = []
        logger.info("Cleared FAISS index and ID map.")

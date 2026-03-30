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
        
        logger.debug(f"Added embedding for employee: {employee_id}. Total count: {len(self.id_map)}")

    def bulk_add(self, employee_ids: List[str], embeddings: np.ndarray):
        """
        Add multiple normalized embeddings at once.
        :param employee_ids: List of employee IDs corresponding to each embedding.
        :param embeddings: Numpy array of shape (N, dimension).
        """
        if embeddings.shape[1] != self.dimension:
            raise ValueError(f"Embedding dimension mismatch: {embeddings.shape[1]} != {self.dimension}")
        if len(employee_ids) != embeddings.shape[0]:
            raise ValueError("Length of employee_ids must match number of embeddings.")
            
        emb_f32 = embeddings.astype('float32')
        self.index.add(emb_f32)
        self.id_map.extend(employee_ids)
        
        logger.info(f"Bulk added {len(employee_ids)} embeddings. Total count: {len(self.id_map)}")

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
        try:
            self.index = faiss.read_index(self.index_path)
            with open(self.id_map_path, 'rb') as f:
                self.id_map = pickle.load(f)
            logger.info(f"Loaded FAISS index from disk. Total records: {self.index.ntotal}")
        except Exception as e:
            logger.error(f"Failed to load FAISS index: {e}")
            raise StorageError(f"Failed to load FAISS index from {self.index_path}: {str(e)}")

    def clear(self):
        """Clear all data from index and mapping."""
        self.index = faiss.IndexFlatIP(self.dimension)
        self.id_map = []
        logger.info("Cleared FAISS index and ID map.")

    def delete(self, employee_id: str) -> bool:
        """
        Delete all embeddings for a specific employee.
        Note: Rebuild from source (SQLite) is preferred over this method.
        """
        indices_to_remove = [i for i, eid in enumerate(self.id_map) if eid == employee_id]
        if not indices_to_remove:
            return False
            
        # Remove from id_map
        self.id_map = [eid for i, eid in enumerate(self.id_map) if i not in indices_to_remove]
            
        # Rebuild index (since FlatIP doesn't support easy deletion)
        new_index = faiss.IndexFlatIP(self.dimension)
        if len(self.id_map) > 0:
            try:
                # Reconstruct remaining vectors
                all_embs = []
                for i in range(self.index.ntotal):
                    if i not in indices_to_remove:
                        all_embs.append(self.index.reconstruct(i))
                
                if all_embs:
                    all_embs_np = np.array(all_embs).astype('float32')
                    new_index.add(all_embs_np)
            except Exception as e:
                logger.error(f"Failed to reconstruct vectors during delete: {e}")
                return False

        self.index = new_index
        # We don't save immediately here, let the caller decide or call save()
        logger.info(f"In-memory deletion: Removed {len(indices_to_remove)} embeddings for {employee_id}")
        return True

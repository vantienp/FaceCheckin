import os
import pickle
from pathlib import Path
from typing import Dict, Optional
import numpy as np


class EmbeddingDB:
    def __init__(self, path: str = None):
        self.path = Path(path or Path(__file__).parents[2] / "data" / "embeddings.pkl")
        self.data: Dict[str, np.ndarray] = {}

    def load(self):
        try:
            if self.path.exists():
                with open(self.path, "rb") as f:
                    raw = pickle.load(f)
                    # ensure numpy arrays
                    self.data = {k: np.asarray(v, dtype=np.float32) for k, v in raw.items()}
            else:
                self.data = {}
        except Exception:
            self.data = {}

    def save(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "wb") as f:
                pickle.dump({k: v.tolist() for k, v in self.data.items()}, f)
        except Exception:
            pass

    def add(self, employee_id: str, vector: np.ndarray):
        self.data[str(employee_id)] = np.asarray(vector, dtype=np.float32)
        self.save()

    def _cosine(self, a: np.ndarray, b: np.ndarray) -> float:
        a = a.astype(np.float32)
        b = b.astype(np.float32)
        na = np.linalg.norm(a)
        nb = np.linalg.norm(b)
        if na == 0 or nb == 0:
            return -1.0
        return float(np.dot(a, b) / (na * nb))

    def search(self, vector: np.ndarray, top_k: int = 1) -> tuple[Optional[str], float]:
        if vector is None:
            return None, -1.0
        if not self.data:
            return None, -1.0

        best_id = None
        best_score = -1.0
        for eid, v in self.data.items():
            score = self._cosine(vector, v)
            if score > best_score:
                best_score = score
                best_id = eid

        return best_id, best_score

import pickle
from pathlib import Path
from typing import Dict, Optional, List, Tuple

import numpy as np

try:
    from .faiss_db import FaissDB
except Exception:
    FaissDB = None


class EmbeddingDB:
    """Backward-compatible EmbeddingDB. Uses FAISS (FaissDB) when available,
    otherwise falls back to the original in-memory/pickle store.

    - load(), save(), add(employee_id, vector), search(vector, top_k=1)
    - If `top_k==1`, `search` returns `(eid, score)` like before. If `top_k>1`,
      returns a `List[Tuple[eid, score]]`.
    """

    def __init__(self, path: str = None):
        default_path = Path(__file__).parents[2] / "data" / "embeddings.pkl"
        self.path = Path(path or default_path)
        self.use_faiss = FaissDB is not None
        self._fallback_data: Dict[str, np.ndarray] = {}
        self._faiss: Optional[FaissDB] = None

        if self.use_faiss:
            # FaissDB will store its own files under data/
            try:
                self._faiss = FaissDB(path=str(self.path.parent))
            except Exception:
                self._faiss = None
                self.use_faiss = False

    def load(self):
        if self.use_faiss and self._faiss is not None:
            try:
                self._faiss.load()
                return
            except Exception:
                # fallback to pickle
                self.use_faiss = False

        try:
            if self.path.exists():
                with open(self.path, "rb") as f:
                    raw = pickle.load(f)
                    self._fallback_data = {k: np.asarray(v, dtype=np.float32) for k, v in raw.items()}
            else:
                self._fallback_data = {}
        except Exception:
            self._fallback_data = {}

    def save(self):
        if self.use_faiss and self._faiss is not None:
            try:
                self._faiss.save()
                return
            except Exception:
                # fall through to pickle save
                pass

        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "wb") as f:
                pickle.dump({k: v.tolist() for k, v in self._fallback_data.items()}, f)
        except Exception:
            pass

    def add(self, employee_id: str, vector: np.ndarray):
        if self.use_faiss and self._faiss is not None:
            try:
                self._faiss.add(employee_id, vector)
                return
            except Exception:
                # fallback to pickle
                self.use_faiss = False

        self._fallback_data[str(employee_id)] = np.asarray(vector, dtype=np.float32)
        self.save()

    def _cosine(self, a: np.ndarray, b: np.ndarray) -> float:
        a = a.astype(np.float32)
        b = b.astype(np.float32)
        na = np.linalg.norm(a)
        nb = np.linalg.norm(b)
        if na == 0 or nb == 0:
            return -1.0
        return float(np.dot(a, b) / (na * nb))

    def search(self, vector: np.ndarray, top_k: int = 1):
        """Search embeddings. Backward compatible: when top_k==1 returns (eid, score),
        otherwise returns List[Tuple[eid, score]]."""
        if vector is None:
            return (None, -1.0) if top_k == 1 else []

        if self.use_faiss and self._faiss is not None:
            try:
                res = self._faiss.search(vector, top_k=top_k)
                if top_k == 1:
                    if not res:
                        return None, -1.0
                    return res[0]
                return res
            except Exception:
                # fallback
                self.use_faiss = False

        if not self._fallback_data:
            return (None, -1.0) if top_k == 1 else []

        # brute-force fallback
        scores: List[Tuple[str, float]] = []
        for eid, v in self._fallback_data.items():
            score = self._cosine(vector, v)
            scores.append((eid, score))

        scores.sort(key=lambda x: x[1], reverse=True)
        if top_k == 1:
            best = scores[0]
            return best
        return scores[:top_k]

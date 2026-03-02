import pickle
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np
import os
from app.core.logger import get_logger

logger = get_logger("FaissDB")

FAISS_DEBUG = os.getenv("IC_DEBUG", "0") == "1"


class FaissDB:
    """Simple FAISS-backed vector store.

    API:
      - load()
      - save()
      - add(employee_id, vector)
      - search(vector, top_k)

    Persists FAISS index to disk plus a pickled list mapping index positions -> employee_id.
    Searches use cosine similarity by normalizing vectors and using inner-product index.
    """

    def __init__(self, path: Optional[str] = None, dim: Optional[int] = None):
        self.root = Path(path) if path else Path(__file__).parents[2] / "data"
        self.index_path = self.root / "faiss.index"
        self.meta_path = self.root / "faiss_meta.pkl"
        self.dim = dim
        self.id_map: List[str] = []
        self.index = None

    def _import_faiss(self):
        try:
            import faiss

            return faiss
        except Exception as exc:  # pragma: no cover - environment may not have faiss
            raise

    def _ensure_index(self, dim: int):
        if self.index is None:
            faiss = self._import_faiss()
            self.dim = dim
            # Use inner-product on normalized vectors to emulate cosine similarity
            self.index = faiss.IndexFlatIP(self.dim)

    def load(self):
        # load mapping
        try:
            if self.meta_path.exists():
                with open(self.meta_path, "rb") as f:
                    self.id_map = pickle.load(f)
            else:
                self.id_map = []

            # load index if exists
            faiss = None
            if self.index_path.exists():
                faiss = self._import_faiss()
                try:
                    self.index = faiss.read_index(str(self.index_path))
                    # infer dim from index
                    self.dim = int(self.index.d)
                except Exception:
                    self.index = None
        except Exception:
            self.id_map = []
            self.index = None

    def save(self):
        self.root.mkdir(parents=True, exist_ok=True)
        # save index
        if self.index is not None:
            faiss = self._import_faiss()
            faiss.write_index(self.index, str(self.index_path))

        # save mapping
        with open(self.meta_path, "wb") as f:
            pickle.dump(self.id_map, f)

    def add(self, employee_id: str, vector: np.ndarray):
        v = np.asarray(vector, dtype=np.float32)
        if v.ndim != 1:
            v = v.ravel()

        # normalize to unit vector for cosine
        norm = np.linalg.norm(v)
        if norm > 0:
            v = v / norm

        self._ensure_index(len(v))

        to_add = np.expand_dims(v, axis=0).astype(np.float32)
        # ensure contiguous memory for faiss
        to_add = np.ascontiguousarray(to_add)
        # add to index and record mapping
        try:
            self.index.add(to_add)
        except Exception:
            # try adding a contiguous copy
            self.index.add(np.ascontiguousarray(to_add))
        self.id_map.append(str(employee_id))
        self.save()

    def search(self, vector: np.ndarray, top_k: int = 1) -> List[Tuple[str, float]]:
        """Return list of (employee_id, score) sorted by descending score (cosine).

        If no results or index missing, returns empty list.
        """
        if vector is None:
            return []
        if self.index is None or len(self.id_map) == 0:
            return []

        # sanity: if index.ntotal mismatches id_map, prefer the smaller to avoid index errors
        try:
            nt = int(self.index.ntotal)
            if nt != len(self.id_map):
                # trim id_map if it's longer, or warn if shorter
                if nt < len(self.id_map):
                    self.id_map = self.id_map[:nt]
                # otherwise leave id_map as-is; results will skip out-of-range idx
        except Exception:
            pass

        if FAISS_DEBUG:
            try:
                nt = int(self.index.ntotal)
                logger.debug(f"Debug: faiss.ntotal={nt} id_map_len={len(self.id_map)} id_map_sample={self.id_map[:10]}")
            except Exception:
                logger.debug("Debug: faiss info unavailable")

        v = np.asarray(vector, dtype=np.float32)
        if v.ndim != 1:
            v = v.ravel()
        norm = np.linalg.norm(v)
        if norm > 0:
            v = v / norm

        q = np.expand_dims(v, axis=0).astype(np.float32)
        D, I = self.index.search(q, top_k)
        results: List[Tuple[str, float]] = []
        for score, idx in zip(D[0], I[0]):
            if int(idx) < 0 or int(idx) >= len(self.id_map):
                continue
            eid = self.id_map[int(idx)]
            results.append((eid, float(score)))

        return results

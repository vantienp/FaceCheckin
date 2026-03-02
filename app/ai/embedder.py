from app.core.logger import get_logger
logger = get_logger("FaceEmbedder")


import numpy as np
import os
from pathlib import Path

# debug flag: set IC_DEBUG=1 to save embedding arrays
EMBED_DEBUG = os.getenv("IC_DEBUG", "0") == "1"
EMBED_DEBUG_DIR = Path(__file__).parents[2] / "data" / "debug"
if EMBED_DEBUG:
	try:
		EMBED_DEBUG_DIR.mkdir(parents=True, exist_ok=True)
	except Exception:
		pass

class FaceEmbedder:
	def __init__(self, model=None, dim: int = 512):
		self.model = model
		self.dim = dim

	def _preprocess(self, face):
		import numpy as _np
		try:
			import cv2 as _cv2
		except Exception:
			_cv2 = None

		arr = _np.asarray(face, dtype=_np.float32)
		# ensure 112x112
		if arr.ndim == 3 and arr.shape[0:2] != (112, 112):
			if _cv2 is not None:
				arr = _cv2.resize(arr, (112, 112))
			else:
				arr = arr[:112, :112]

		# convert HWC -> CHW and add batch
		if arr.ndim == 3:
			arr = arr[:, :, ::-1]  # BGR->RGB
			arr = arr.transpose(2, 0, 1)
		arr = arr.astype(_np.float32) / 255.0
		arr = arr[np.newaxis, :]
		return arr

	def embed(self, face) -> np.ndarray:
		"""
		Placeholder embedder: when an ONNX model is provided it should run
		inference; otherwise return a deterministic pseudo-embedding.
		"""
		if face is None:
			vec = np.zeros(self.dim, dtype=np.float32)
			return vec

		# If a real model is provided, try to call it
		if self.model is not None:
			try:
				import time
				t0 = time.time()
				inp = self._preprocess(face)
				out = self.model.infer(inp)
				t1 = time.time()
				logger.debug(f"embedder infer took {(t1-t0)*1000:.1f}ms")
				vec = np.asarray(out[0]).reshape(-1)
				vec = vec.astype(np.float32)
				norm = np.linalg.norm(vec) or 1.0
				if EMBED_DEBUG:
					try:
						import time as _t
						logger.debug(f"Debug: raw embedding norm={norm} shape={vec.shape}")
						_np = np
						_np.save(str(EMBED_DEBUG_DIR / f"embed_raw_{int(_t.time()*1000)}.npy"), vec)
					except Exception:
						pass
				return vec / norm
			except Exception as e:
				logger.exception("embedder infer failed: %s", e)
				pass

		# deterministic pseudo vector from pixel statistics
		arr = np.asarray(face, dtype=np.float32)
		vec = np.concatenate([
			[arr.mean(), arr.std(), arr.max() - arr.min()],
			np.zeros(self.dim - 3, dtype=np.float32),
		])
		norm = np.linalg.norm(vec) or 1.0
		if EMBED_DEBUG:
			try:
				import time as _t
				logger.debug(f"Debug: pseudo embedding norm={norm} shape={vec.shape}")
				np.save(str(EMBED_DEBUG_DIR / f"embed_pseudo_{int(_t.time()*1000)}.npy"), vec)
			except Exception:
				pass
		return vec / norm

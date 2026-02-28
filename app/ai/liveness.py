from app.core.logger import get_logger

logger = get_logger("LivenessChecker")


class LivenessChecker:
	def __init__(self, model=None):
		self.model = model

	def is_real(self, face_crop) -> bool:
		"""
		Lightweight liveness check: placeholder that always returns True.
		Replace with MiniFASNet inference when available.
		"""
		if face_crop is None:
			return False

		# If a real model is provided, try to use it
		if self.model is not None:
			try:
				import time
				t0 = time.time()
				import numpy as _np
				try:
					import cv2 as _cv2
				except Exception:
					_cv2 = None

				arr = _np.asarray(face_crop, dtype=_np.float32)
				if arr.ndim == 3 and arr.shape[0:2] != (112, 112):
					if _cv2 is not None:
						arr = _cv2.resize(arr, (112, 112))
					else:
						arr = arr[:112, :112]

				# BGR->RGB, CHW, batch
				if arr.ndim == 3:
					arr = arr[:, :, ::-1]
					arr = arr.transpose(2, 0, 1)
				arr = arr.astype(_np.float32) / 255.0
				arr = arr[_np.newaxis, :]

				out = self.model.infer(arr)
				t1 = time.time()
				logger.debug(f"liveness infer took {(t1-t0)*1000:.1f}ms")
				# assume model outputs a score array [1, 2] or [1,1]
				res = _np.asarray(out[0]).reshape(-1)
				# heuristic: take first element or sigmoid on first
				score = float(res[0]) if res.size > 0 else 0.0
				# If outputs are logits, apply sigmoid
				try:
					from math import exp
					if score < -1 or score > 1:
						# treat as logit
						score = 1.0 / (1.0 + exp(-score))
				except Exception:
					pass
				return float(score) >= 0.5
			except Exception:
				pass

		return True
logger = get_logger("LivenessChecker")

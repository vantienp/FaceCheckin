import cv2
import numpy as np
from app.core.types import FaceBox
from app.core.logger import get_logger
import time

logger = get_logger("FaceDetector")


class FaceDetector:
	"""Lightweight fallback detector using OpenCV Haar cascade.

	This is a placeholder for the real SCRFD ONNX detector. It returns
	a list of `FaceBox` instances compatible with the pipeline.
	"""

	def __init__(self, model=None):
		self.model = model
		try:
			self._haar = cv2.CascadeClassifier(
				cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
			)
		except Exception:
			self._haar = None

		# if model is an OnnxModel wrapper, keep it
		self.onnx = None
		try:
			# accept either path string or OnnxModel-like
			if model is not None:
				if hasattr(model, "infer"):
					self.onnx = model
		except Exception:
			self.onnx = None

	def detect(self, frame: np.ndarray) -> list[FaceBox]:
		if frame is None:
			return []

		h, w = frame.shape[:2]
		gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

		faces = []

		# If ONNX detector is available, attempt to use it
		if self.onnx is not None:
			try:
				t0 = time.time()
				inp = gray.astype(np.float32) / 255.0
				# model may expect CHW; convert gray->RGB efficiently
				try:
					import cv2 as _cv2
					inp = _cv2.cvtColor((gray).astype(_cv2.CV_8U), _cv2.COLOR_GRAY2RGB).astype(np.float32) / 255.0
				except Exception:
					import numpy as _np
					inp = _np.stack([inp, inp, inp], axis=2)

				# BGR->RGB (cv2 produced RGB from gray->RGB already), ensure CHW
				inp = inp[:, :, ::-1]
				inp = inp.transpose(2, 0, 1)
				inp = inp[np.newaxis, :]
				out = self.onnx.infer(inp)
				# heuristic: sometimes detector outputs boxes in out[0]
				arr0 = out[0]
				t1 = time.time()
				logger.debug(f"onnx detector infer took {(t1-t0)*1000:.1f}ms")
				import numpy as _np
				arr0 = _np.asarray(arr0)
				if arr0.ndim >= 2 and arr0.shape[-1] >= 4:
					for r in arr0.reshape(-1, arr0.shape[-1]):
						x1, y1, x2, y2 = map(int, r[0:4])
						# clamp
						x1 = max(0, x1)
						y1 = max(0, y1)
						x2 = min(w, x2)
						y2 = min(h, y2)
						landmark = _np.array([[x1, y1], [x2, y1], [x2, y2], [x1, y2]])
						faces.append(FaceBox(bbox=(x1, y1, x2, y2), landmark=landmark, score=float(r[4]) if r.size>4 else 1.0))
			except Exception:
				faces = []

		# fallback to Haar cascade if ONNX didn't produce results
		if not faces and self._haar is not None:
			rects = self._haar.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(48, 48))
			for (x, y, fw, fh) in rects:
				x1, y1, x2, y2 = int(x), int(y), int(x + fw), int(y + fh)
				landmark = np.array([[x1, y1], [x2, y1], [x2, y2], [x1, y2]])
				faces.append(FaceBox(bbox=(x1, y1, x2, y2), landmark=landmark, score=1.0))

		return faces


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
		# grayscale for Haar fallback
		try:
			gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
		except Exception:
			gray = None
		faces = []

		# If ONNX detector is available, attempt to use it (SCRFD decoder)
		if self.onnx is not None:
			try:
				# determine model input shape
				input_shape = None
				try:
					inputs = self.onnx.session.get_inputs()
					if inputs:
						shape = inputs[0].shape  # e.g. [1,3,640,640]
						# attempt to extract H,W
						if len(shape) >= 4 and shape[-2] is not None and shape[-1] is not None:
							input_shape = (int(shape[-1]), int(shape[-2]))
				except Exception:
					input_shape = None

				# default to 640x640 if unknown
				if input_shape is None:
					input_shape = (640, 640)

				# letterbox resize + normalize
				from .scrfd_decoder import letterbox, decode_scrfd
				resized, (scale, pad_w, pad_h) = letterbox(frame, input_shape)
				# convert BGR->RGB and normalize 0..1
				img = resized[:, :, ::-1].astype("float32") / 255.0
				# CHW
				inp = img.transpose(2, 0, 1)[np.newaxis, :]
				# infer
				try:
					t0 = time.time()
					outs = self.onnx.infer(inp)
					t1 = time.time()
					logger.debug(f"onnx detector infer took {(t1-t0)*1000:.1f}ms")
				except Exception:
					outs = self.onnx.infer(inp)

				# decode outputs (map back to original image size)
				try:
					results = decode_scrfd(outs, input_shape, (w, h), conf_threshold=0.35, iou_threshold=0.4)
					faces = results
				except Exception:
					faces = []
			except Exception:
				faces = []

		# fallback to Haar cascade if ONNX didn't produce results
		if not faces and self._haar is not None and gray is not None:
			try:
				rects = self._haar.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(48, 48))
				for (x, y, fw, fh) in rects:
					x1, y1, x2, y2 = int(x), int(y), int(x + fw), int(y + fh)
					landmark = np.array([[x1, y1], [x2, y1], [x2, y2], [x1, y2]])
					faces.append(FaceBox(bbox=(x1, y1, x2, y2), landmark=landmark, score=1.0))
			except Exception:
				pass

		return faces


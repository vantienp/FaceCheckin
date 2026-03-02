from app.core.types import FaceResult
from app.core.logger import get_logger
import time
import os
from pathlib import Path

logger = get_logger("FacePipeline")

# debug flag: set environment variable IC_DEBUG=1 to enable saving aligned crops and embeddings
DEBUG_SAVE = os.getenv("IC_DEBUG", "0") == "1"
DEBUG_DIR = Path(__file__).parents[2] / "data" / "debug"
if DEBUG_SAVE:
	try:
		DEBUG_DIR.mkdir(parents=True, exist_ok=True)
	except Exception:
		pass


class FacePipeline:
	def __init__(self, detector, aligner, liveness, embedder, selector=None):
		self.detector = detector
		self.aligner = aligner
		self.liveness = liveness
		self.embedder = embedder
		# selector can be a module or callable; if None attempt to import default
		if selector is None:
			try:
				from app.vision import face_selector as _fs

				self.selector = _fs
			except Exception:
				self.selector = None
		else:
			self.selector = selector

	def process(self, frame):
		st = time.time()
		faces = self.detector.detect(frame)
		logger.debug(f"detect returned {len(faces)} faces in {(time.time()-st)*1000:.1f}ms")
		results = []

		# if a selector is available, prefer the top candidate(s)
		if self.selector is not None:
			try:
				# selector.select_faces returns ordered FaceBox list
				faces = self.selector.select_faces(faces, frame, top_k=1)
			except Exception:
				pass

		for face in faces:
			st_face = time.time()
			crop = None
			try:
				crop = self.aligner(frame, face.landmark, face.bbox)
			except Exception:
				crop = frame

			# debug: save aligned crop
			if DEBUG_SAVE and crop is not None:
				try:
					fname = DEBUG_DIR / f"aligned_{int(time.time()*1000)}_{face.bbox[0]}_{face.bbox[1]}.jpg"
					import cv2 as _cv2
					_cv2.imwrite(str(fname), crop)
				except Exception:
					pass

			real = False
			try:
				real = bool(self.liveness.is_real(crop))
			except Exception as e:
				logger.exception("Liveness check failed: %s", e)
				real = False

			embedding = None
			if real:
				try:
					embedding = self.embedder.embed(crop)
				except Exception as e:
					logger.exception("Embedder failed: %s", e)

				# debug: log embedding norm and optionally save
				if DEBUG_SAVE and embedding is not None:
					try:
						import numpy as _np
						norm = float(_np.linalg.norm(embedding))
						logger.debug(f"Debug: embedding norm={norm} bbox={face.bbox}")
						# save vector
						try:
							_np.save(str(DEBUG_DIR / f"emb_{int(time.time()*1000)}.npy"), embedding)
						except Exception:
							pass
					except Exception:
						pass

			results.append(
				FaceResult(bbox=face.bbox, embedding=embedding, liveness=real, tracker_id=None)
			)
			logger.info(f"face processed: bbox={face.bbox} liveness={real} embedding={'present' if embedding is not None else 'none'} time_ms={(time.time()-st_face)*1000:.1f}")

		return results


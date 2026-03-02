from app.core.types import FaceResult
from app.core.logger import get_logger
import time

logger = get_logger("FacePipeline")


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

			results.append(
				FaceResult(bbox=face.bbox, embedding=embedding, liveness=real, tracker_id=None)
			)
			logger.info(f"face processed: bbox={face.bbox} liveness={real} embedding={'present' if embedding is not None else 'none'} time_ms={(time.time()-st_face)*1000:.1f}")

		return results


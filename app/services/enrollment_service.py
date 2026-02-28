from typing import List
import numpy as np


class EnrollmentService:
	def __init__(self, pipeline, db):
		self.pipeline = pipeline
		self.db = db

	def enroll(self, employee_id: str, frames: List) -> bool:
		"""
		Enroll by processing multiple frames and averaging embeddings from
		frames that pass liveness. `frames` can be a single image or list.
		"""
		if frames is None:
			return False

		if not isinstance(frames, list):
			frames = [frames]

		embeds = []
		for f in frames:
			results = self.pipeline.process(f)
			if not results:
				continue
			# take first face result
			r = results[0]
			if r.embedding is not None:
				embeds.append(np.asarray(r.embedding, dtype=np.float32))

		if not embeds:
			return False

		# average embeddings
		emb = np.mean(np.stack(embeds, axis=0), axis=0)
		# normalize
		norm = np.linalg.norm(emb) or 1.0
		emb = emb / norm

		self.db.add(employee_id, emb)
		return True

import numpy as np


def align_face(image: np.ndarray, landmark: np.ndarray, bbox: tuple | None = None) -> np.ndarray:
	"""
	Simple crop+pad aligner: crop the bbox area from the image.
	This is intentionally small and deterministic; replace with
	affine alignment based on landmarks when integrating real models.
	"""
	h, w = image.shape[:2]

	if bbox is not None:
		x1, y1, x2, y2 = bbox
	else:
		# fallback to bounding from landmarks
		xs = landmark[:, 0]
		ys = landmark[:, 1]
		x1, y1 = int(xs.min()), int(ys.min())
		x2, y2 = int(xs.max()), int(ys.max())

	# clamp
	x1 = max(0, x1)
	y1 = max(0, y1)
	x2 = min(w, x2)
	y2 = min(h, y2)

	if x2 <= x1 or y2 <= y1:
		return np.zeros((112, 112, 3), dtype=image.dtype)

	crop = image[y1:y2, x1:x2].copy()

	# resize to a canonical size for embedder
	try:
		import cv2

		crop = cv2.resize(crop, (112, 112))
	except Exception:
		# if cv2 missing, attempt simple numpy resize via slicing (no-op)
		pass

	return crop

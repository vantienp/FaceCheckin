import numpy as np
from typing import List

from app.core.logger import get_logger
from app.core.types import FaceBox

logger = get_logger("FaceSelector")


def _sharpness(crop) -> float:
    try:
        import cv2

        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        return float(cv2.Laplacian(gray, cv2.CV_64F).var())
    except Exception:
        return 0.0


def _frontal_score(landmark: np.ndarray) -> float:
    # heuristic: measure symmetry of left/right landmarks when available
    try:
        if landmark is None or len(landmark.shape) != 2:
            return 0.0
        pts = landmark.astype(float)
        # attempt 5-point layout: left eye, right eye, nose, left mouth, right mouth
        if pts.shape[0] >= 5:
            left_eye = pts[0]
            right_eye = pts[1]
            nose = pts[2]
            # symmetry: nose x should be near midpoint between eyes
            mid_x = 0.5 * (left_eye[0] + right_eye[0])
            dx = abs(nose[0] - mid_x)
            eye_dist = max(np.linalg.norm(left_eye - right_eye), 1e-6)
            return float(max(0.0, 1.0 - (dx / eye_dist)))
        # fallback: low confidence
        return 0.5
    except Exception:
        return 0.0


def score_face(face: FaceBox, frame) -> float:
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = face.bbox
    area = max(1, (x2 - x1) * (y2 - y1)) / float(w * h)

    # crop for sharpness
    try:
        crop = frame[y1:y2, x1:x2]
    except Exception:
        crop = None

    sharp = _sharpness(crop) if crop is not None and crop.size else 0.0
    frontal = _frontal_score(face.landmark) if hasattr(face, "landmark") else 0.0

    # combine: area weight 0.4, sharpness normalized 0.4 (soft), frontal 0.2
    sharp_norm = min(sharp / 100.0, 1.0)
    score = 0.4 * area + 0.4 * sharp_norm + 0.2 * frontal
    return float(score)


def select_faces(faces: List[FaceBox], frame, top_k: int = 1) -> List[FaceBox]:
    """Select the top_k faces based on heuristic score.

    Returns a (possibly empty) list of FaceBox objects ordered by score desc.
    """
    if not faces:
        return []

    scored = []
    for f in faces:
        try:
            s = score_face(f, frame)
        except Exception:
            s = 0.0
        scored.append((s, f))

    scored.sort(key=lambda x: x[0], reverse=True)
    selected = [f for (_, f) in scored[:max(1, top_k)]]
    logger.debug("selected %d faces (top_k=%d)", len(selected), top_k)
    return selected

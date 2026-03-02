import numpy as np
from app.core.logger import get_logger

logger = get_logger("FaceAlignment")


def _canonical_5pt(output_size=(112, 112)):
    w, h = output_size
    # canonical positions (left eye, right eye, nose, left mouth, right mouth)
    return np.array(
        [
            [int(0.3 * w), int(0.35 * h)],
            [int(0.7 * w), int(0.35 * h)],
            [int(0.5 * w), int(0.55 * h)],
            [int(0.35 * w), int(0.75 * h)],
            [int(0.65 * w), int(0.75 * h)],
        ],
        dtype=np.float32,
    )


def align_landmarks(image: np.ndarray, landmark: np.ndarray, bbox: tuple | None = None, output_size=(112, 112)) -> np.ndarray:
    """Align face using similarity transform estimated from landmarks.

    Falls back to simple bbox crop+resize when landmarks are insufficient.
    """
    try:
        import cv2

        if landmark is None or len(landmark.shape) != 2 or landmark.shape[0] < 2:
            # fallback to bbox crop
            if bbox is None:
                return np.zeros((output_size[1], output_size[0], 3), dtype=image.dtype)
            x1, y1, x2, y2 = bbox
            crop = image[y1:y2, x1:x2].copy()
            return cv2.resize(crop, output_size)

        pts = landmark.astype(np.float32)
        # If we have >=5 pts, use canonical 5 points mapping
        if pts.shape[0] >= 5:
            src = pts[:5]
            dst = _canonical_5pt(output_size)
        elif pts.shape[0] >= 3:
            # use first 3 points
            src = pts[:3]
            h, w = output_size[1], output_size[0]
            dst = np.array([[0.3 * w, 0.35 * h], [0.7 * w, 0.35 * h], [0.5 * w, 0.6 * h]], dtype=np.float32)
        else:
            if bbox is None:
                return np.zeros((output_size[1], output_size[0], 3), dtype=image.dtype)
            x1, y1, x2, y2 = bbox
            crop = image[y1:y2, x1:x2].copy()
            return cv2.resize(crop, output_size)

        M, inliers = cv2.estimateAffinePartial2D(src, dst, method=cv2.LMEDS)
        if M is None:
            # fallback to bbox
            if bbox is not None:
                x1, y1, x2, y2 = bbox
                crop = image[y1:y2, x1:x2].copy()
                return cv2.resize(crop, output_size)
            return np.zeros((output_size[1], output_size[0], 3), dtype=image.dtype)

        aligned = cv2.warpAffine(image, M, output_size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return aligned
    except Exception as e:
        logger.exception("Alignment failed: %s", e)
        # fallback safe crop
        try:
            if bbox:
                import cv2 as _cv

                x1, y1, x2, y2 = bbox
                crop = image[y1:y2, x1:x2].copy()
                return _cv.resize(crop, output_size)
        except Exception:
            pass
        return np.zeros((output_size[1], output_size[0], 3), dtype=image.dtype)

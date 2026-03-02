import time
from typing import List, Optional, Tuple

import numpy as np

try:
    # prefer landmark-based aligner when available
    from app.vision.alignment import align_landmarks as align_face
except Exception:
    from app.vision.face_cropper import align_face
from app.core.logger import get_logger

logger = get_logger("EnrollmentService")


class EnrollmentService:
    """Capture multiple frames, apply quality filters, liveness, embed and store average embedding.

    Usage:
      svc = EnrollmentService(detector, embedder, liveness, db)
      success, vec = svc.enroll_from_camera('emp123', required_frames=7)
    """

    def __init__(self, detector, embedder, liveness, db,
                 min_face_width: int = 48,
                 blur_threshold: float = 10.0,
                 required_frames: int = 5,
                 max_frames: int = 200):
        self.detector = detector
        self.embedder = embedder
        self.liveness = liveness
        self.db = db
        self.min_face_width = int(min_face_width)
        self.blur_threshold = float(blur_threshold)
        self.required_frames = int(required_frames)
        self.max_frames = int(max_frames)

    def _is_blurry(self, img) -> bool:
        try:
            import cv2

            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            fm = cv2.Laplacian(gray, cv2.CV_64F).var()
            return fm < self.blur_threshold
        except Exception:
            return False

    def _face_size_ok(self, bbox) -> bool:
        x1, y1, x2, y2 = bbox
        return (x2 - x1) >= self.min_face_width

    def enroll_from_frames(self, employee_id: str, frames: List[np.ndarray]) -> Tuple[bool, Optional[np.ndarray]]:
        vecs: List[np.ndarray] = []
        attempts = 0
        for frame in frames:
            if len(vecs) >= self.required_frames or attempts >= self.max_frames:
                break
            attempts += 1
            faces = []
            try:
                faces = self.detector.detect(frame)
            except Exception:
                faces = []

            if not faces:
                continue

            face = faces[0]
            if not self._face_size_ok(face.bbox):
                continue

            crop = align_face(frame, face.landmark, face.bbox)
            if crop is None:
                continue

            if self._is_blurry(crop):
                continue

            if not self.liveness.is_real(crop):
                continue

            emb = self.embedder.embed(crop)
            if emb is None:
                continue
            vecs.append(np.asarray(emb, dtype=np.float32))

        if len(vecs) < max(1, self.required_frames // 2):
            logger.info("Enrollment failed: insufficient quality frames (%d) for %s", len(vecs), employee_id)
            return False, None

        avg = np.mean(np.stack(vecs, axis=0), axis=0)
        # normalize
        norm = np.linalg.norm(avg) or 1.0
        avg = (avg / norm).astype(np.float32)

        try:
            self.db.add(employee_id, avg)
            logger.info("Enrolled %s (%d frames) into DB", employee_id, len(vecs))
            return True, avg
        except Exception as e:
            logger.exception("Failed to save embedding for %s: %s", employee_id, e)
            return False, None

    def enroll_from_camera(self, employee_id: str, cam_index: int = 0, required_frames: Optional[int] = None) -> Tuple[bool, Optional[np.ndarray]]:
        import cv2

        req = required_frames or self.required_frames
        cap = cv2.VideoCapture(cam_index)
        collected_frames: List[np.ndarray] = []
        start = time.time()
        max_attempts = self.max_frames
        attempts = 0
        try:
            while attempts < max_attempts and len(collected_frames) < req:
                ret, frame = cap.read()
                if not ret or frame is None:
                    attempts += 1
                    time.sleep(0.05)
                    continue

                collected_frames.append(frame)
                attempts += 1
        finally:
            try:
                cap.release()
            except Exception:
                pass

        return self.enroll_from_frames(employee_id, collected_frames)


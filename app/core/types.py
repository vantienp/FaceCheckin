from dataclasses import dataclass
import numpy as np

@dataclass
class FaceBox:
    """
    Represent a detected face box with landmark and score.
    bbox: (x1, y1, x2, y2)
    landmark: numpy array of shape (5, 2)
    score: detection confidence score
    """
    bbox: tuple
    landmark: np.ndarray
    score: float

@dataclass
class FaceResult:
    """
    Represent the final result of face processing.
    """
    bbox: tuple
    embedding: np.ndarray | None = None
    liveness: bool = False
    liveness_score: float = 0.0
    tracker_id: int | None = None
    score: float = 0.0

@dataclass
class DetectionResult:
    """
    Represent the result of a face detector on a single frame.
    """
    faces: list[FaceBox]
    original_shape: tuple  # (h, w)
    frame_id: int = 0

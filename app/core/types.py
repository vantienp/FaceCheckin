from dataclasses import dataclass
from typing import Tuple, Optional
import numpy as np


@dataclass
class FaceBox:
	bbox: Tuple[int, int, int, int]
	landmark: np.ndarray
	score: float


@dataclass
class FaceResult:
	bbox: Tuple[int, int, int, int]
	embedding: Optional[np.ndarray]
	liveness: bool
	tracker_id: Optional[int]


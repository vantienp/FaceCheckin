from typing import Tuple, Dict, Optional
import numpy as np
from app.configs.setting import settings
from app.core.types import FaceBox

class FaceGuide:
    """
    Logic to validate face positioning within the camera guide box.
    Uses percentage-based calculations for consistency across camera resolutions.
    """
    def __init__(self):
        self.ratio = settings.get("face_guide", "ratio", default=0.4)
        self.size_min = settings.get("face_guide", "size_min", default=0.7)
        self.size_max = settings.get("face_guide", "size_max", default=1.2)
        self.center_offset = settings.get("face_guide", "center_offset", default=0.3)

    def get_guide_box(self, frame_shape: Tuple[int, int]) -> Tuple[int, int, int, int]:
        """
        Calculate guide box (x1, y1, x2, y2) centered in frame.
        """
        h, w = frame_shape[:2]
        guide_size = int(min(h, w) * self.ratio)
        
        cx, cy = w // 2, h // 2
        
        x1 = cx - guide_size // 2
        y1 = cy - guide_size // 2
        x2 = cx + guide_size // 2
        y2 = cy + guide_size // 2
        
        return (x1, y1, x2, y2)

    def validate(self, face: FaceBox, frame_shape: Tuple[int, int]) -> Tuple[str, bool]:
        """
        Check if the face is correctly positioned within the guide box.
        Returns: (status_message, is_valid)
        """
        h, w = frame_shape[:2]
        guide_box = self.get_guide_box(frame_shape)
        guide_size = guide_box[2] - guide_box[0]
        
        x1, y1, x2, y2 = face.bbox
        face_w = x2 - x1
        face_h = y2 - y1
        face_size = max(face_w, face_h)
        
        # 1. Size check
        if face_size < guide_size * self.size_min:
            return "MOVE_CLOSER", False
        if face_size > guide_size * self.size_max:
            return "MOVE_BACK", False
            
        # 2. Centering check
        face_cx = (x1 + x2) / 2
        face_cy = (y1 + y2) / 2
        frame_cx, frame_cy = w / 2, h / 2
        
        dx = abs(face_cx - frame_cx)
        dy = abs(face_cy - frame_cy)
        
        if dx > guide_size * self.center_offset or dy > guide_size * self.center_offset:
            return "CENTER_FACE", False
            
        return "OK", True

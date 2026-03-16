from typing import List, Optional
from app.core.types import FaceBox

def select_largest_face(faces: List[FaceBox]) -> Optional[FaceBox]:
    """
    Select the largest face from a list of detections based on bounding box area.
    This ensures we pick the closest person to the camera.
    """
    if not faces:
        return None
        
    def face_area(f: FaceBox):
        x1, y1, x2, y2 = f.bbox
        return (x2 - x1) * (y2 - y1)
        
    # We could also combine with confidence score: area * score
    return max(faces, key=face_area)

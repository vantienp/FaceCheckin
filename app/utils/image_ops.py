import cv2
import numpy as np
import base64
from typing import Tuple, Optional

def base64_to_cv2(b64_string: str) -> Optional[np.ndarray]:
    """
    Convert a Base64 encoded image string to an OpenCV image (NumPy array).
    Supports strings with or without 'data:image/...;base64,' prefix.
    """
    try:
        if "," in b64_string:
            b64_string = b64_string.split(",")[1]
            
        img_data = base64.b64decode(b64_string)
        nparr = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        return frame
    except Exception:
        return None

def draw_corner_rect(frame, bbox, color=(0, 255, 0), thickness=2, line_length=20):
    """
    Draw a corner-only bounding box around the detected face.
    """
    x1, y1, x2, y2 = map(int, bbox)
    
    # Top-left corner
    cv2.line(frame, (x1, y1), (x1 + line_length, y1), color, thickness)
    cv2.line(frame, (x1, y1), (x1, y1 + line_length), color, thickness)
    
    # Top-right corner
    cv2.line(frame, (x2, y1), (x2 - line_length, y1), color, thickness)
    cv2.line(frame, (x2, y1), (x2, y1 + line_length), color, thickness)
    
    # Bottom-left corner
    cv2.line(frame, (x1, y2), (x1 + line_length, y2), color, thickness)
    cv2.line(frame, (x1, y2), (x1, y2 - line_length), color, thickness)
    
    # Bottom-right corner
    cv2.line(frame, (x2, y2), (x2 - line_length, y2), color, thickness)
    cv2.line(frame, (x2, y2), (x2, y2 - line_length), color, thickness)
    
    return frame

def draw_face_guide(frame: np.ndarray, guide_box: Tuple[int, int, int, int], is_valid: bool = False):
    """
    Draw a dimmed overlay on the outer region and a square guide box in the center.
    Optimized using NumPy slicing for better performance.
    """
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = guide_box
    
    # Dim the outer regions using NumPy slicing (avoid frame.copy() and bitwise ops)
    # Top region
    if y1 > 0:
        frame[0:y1, :] = (frame[0:y1, :] * 0.4).astype(np.uint8)
    # Bottom region
    if y2 < h:
        frame[y2:h, :] = (frame[y2:h, :] * 0.4).astype(np.uint8)
    # Left region (middle height)
    if x1 > 0:
        frame[y1:y2, 0:x1] = (frame[y1:y2, 0:x1] * 0.4).astype(np.uint8)
    # Right region (middle height)
    if x2 < w:
        frame[y1:y2, x2:w] = (frame[y1:y2, x2:w] * 0.4).astype(np.uint8)
    
    # 2. Draw the guide box boundary
    color = (0, 255, 0) if is_valid else (255, 255, 0) # Cyan if not OK, Green if OK
    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 1)
    
    return frame

def draw_feedback(frame: np.ndarray, message: str, color: Tuple[int, int, int] = (0, 255, 255)):
    """
    Draw a feedback message at the top or bottom center of the frame.
    """
    h, w = frame.shape[:2]
    font = cv2.FONT_HERSHEY_DUPLEX
    scale = 0.8
    thickness = 1
    
    # Get text size
    (tw, th), baseline = cv2.getTextSize(message, font, scale, thickness)
    
    # Center position
    tx = (w - tw) // 2
    ty = h - 40 # 40 pixels from bottom
    
    # Draw background box for text readability
    cv2.rectangle(frame, (tx - 10, ty - th - 10), (tx + tw + 10, ty + 10), (0, 0, 0), -1)
    
    # Draw text
    cv2.putText(frame, message, (tx, ty), font, scale, color, thickness, cv2.LINE_AA)
    
    return frame

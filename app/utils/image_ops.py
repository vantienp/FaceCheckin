import cv2
import numpy as np
from typing import Tuple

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
    """
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = guide_box
    
    # 1. Dim the outer region (using a mask)
    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.rectangle(mask, (x1, y1), (x2, y2), 255, -1)
    
    # Overlay for dimming (black with alpha)
    overlay = frame.copy()
    overlay = (overlay * 0.4).astype(np.uint8) # Darken entire frame
    
    # Combine original frame (inside guide) and darkened overlay (outside guide)
    mask_inv = cv2.bitwise_not(mask)
    frame_inside = cv2.bitwise_and(frame, frame, mask=mask)
    frame_outside = cv2.bitwise_and(overlay, overlay, mask=mask_inv)
    
    final_frame = cv2.add(frame_inside, frame_outside)
    
    # 2. Draw the guide box boundary (thin blue/cyan if adjusting, green if OK)
    color = (0, 255, 0) if is_valid else (255, 255, 0) # Cyan if not OK, Green if OK
    cv2.rectangle(final_frame, (x1, y1), (x2, y2), color, 1)
    
    # Update the frame in-place
    np.copyto(frame, final_frame)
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

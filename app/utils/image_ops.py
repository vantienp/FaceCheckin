import cv2
import numpy as np

def draw_corner_rect(frame, bbox, color=(0, 255, 0), thickness=2, line_length=20):
    """
    Draw a corner-only bounding box around the detected face.
    :param frame: The image frame to draw on.
    :param bbox: Bounding box (x1, y1, x2, y2).
    :param color: BGR color of the frame.
    :param thickness: Thickness of the lines.
    :param line_length: Length of the corner lines.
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

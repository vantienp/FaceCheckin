import cv2
import numpy as np
from skimage import transform as trans
from app.core.logger import get_logger

logger = get_logger("FaceAligner")

class FaceAligner:
    """
    Face Alignment using Similarity Transformation based on ArcFace template.
    Produces a standard 112x112 face image.
    """
    def __init__(self, output_size: int = 112):
        self.output_size = output_size
        
        # Standard ArcFace template for 112x112
        self.src_pts = np.array([
            [38.2946, 51.6963],  # Left eye
            [73.5318, 51.5014],  # Right eye
            [56.0252, 71.7366],  # Nose tip
            [41.5493, 92.3655],  # Left mouth corner
            [70.7299, 92.2041]   # Right mouth corner
        ], dtype=np.float32)
        
        # Scale template if output size is different from 112
        if self.output_size != 112:
            self.src_pts = self.src_pts * (self.output_size / 112.0)

    def align(self, frame: np.ndarray, landmarks: np.ndarray) -> np.ndarray:
        """
        Align face from frame using 5-point landmarks.
        :param frame: Original image (BGR)
        :param landmarks: 5 landmarks (x, y) as numpy array of shape (5, 2)
        :return: Aligned face image (112x112, BGR)
        """
        if landmarks.shape != (5, 2):
            logger.error(f"Invalid landmarks shape: {landmarks.shape}. Expected (5, 2).")
            # Return a default empty image or handle appropriately
            return np.zeros((self.output_size, self.output_size, 3), dtype=np.uint8)

        # Estimate similarity transform matrix
        tform = trans.SimilarityTransform.from_estimate(landmarks, self.src_pts)
        M = tform.params[0:2, :] # Get 2x3 affine matrix

        # Warp the face to standard template
        aligned_face = cv2.warpAffine(
            frame, 
            M, 
            (self.output_size, self.output_size), 
            borderValue=0.0
        )
        
        return aligned_face

    def align_multiple(self, frame: np.ndarray, all_landmarks: list) -> list:
        """
        Align multiple faces in a single frame.
        """
        return [self.align(frame, lmk) for lmk in all_landmarks]

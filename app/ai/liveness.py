import cv2
import numpy as np
from app.core.onnx_model import OnnxModel
from app.core.logger import get_logger
from app.configs.setting import settings

logger = get_logger("LivenessCheck")

class LivenessCheck:
    """
    Liveness Detection using MiniFASNetV2.
    Determines if a face is real or a spoof (photo/video).
    """
    def __init__(self, model_path: str = None):
        if model_path is None:
            model_path = settings.get("models", "liveness")
            
        self.model = OnnxModel(model_path)
        self.input_size = (80, 80) # Based on MiniFASNetV2 spec

    def preprocess(self, face_img: np.ndarray) -> np.ndarray:
        """
        Resize and normalize face image for liveness model.
        :param face_img: Aligned face image (BGR)
        """
        img = cv2.resize(face_img, self.input_size)
        # MiniFASNetV2 usually expects (1, 3, 80, 80)
        blob = cv2.dnn.blobFromImage(img, 1.0, self.input_size, (0, 0, 0), swapRB=True)
        return blob

    def is_real(self, face_img: np.ndarray, threshold: float = 0.5) -> bool:
        """
        Predict if the face is real.
        :param face_img: Aligned face image
        :return: True if real, False otherwise
        """
        blob = self.preprocess(face_img)
        outputs = self.model.forward(blob)
        
        # Output is (1, 3) - logits for [fake, real, fake2] or similar
        # Applying softmax to get probabilities
        logits = outputs[0][0]
        probs = np.exp(logits) / np.sum(np.exp(logits))
        
        # Index 1 is usually "real" in MiniFASNetV2 standard exports
        real_score = probs[1]
        
        is_real_face = real_score > threshold
        logger.debug(f"Liveness score: {real_score:.4f}, Is real: {is_real_face}")
        
        return is_real_face

import cv2
import numpy as np
from app.core.onnx_model import OnnxModel
from app.core.logger import get_logger
from app.core.config import settings

logger = get_logger("FaceEmbedder")

class FaceEmbedder:
    """
    Face Feature Extraction using MobileFaceNet/ArcFace.
    Produces a 512D vector for face recognition.
    """
    def __init__(self, model_path: str = None):
        if model_path is None:
            model_path = settings.models.embedder
            
        self.model = OnnxModel(model_path, num_threads=settings.runtime.num_threads)
        self.input_size = (112, 112) # Based on MobileFaceNet spec

    def preprocess(self, aligned_face: np.ndarray) -> np.ndarray:
        """
        Normalize face image for embedding model.
        :param aligned_face: Aligned face image (112x112, BGR)
        """
        # ArcFace/MobileFaceNet normalization: (x - 127.5) / 128.0
        # Blob already handles this with mean=(127.5, 127.5, 127.5) and scalefactor=1/128
        blob = cv2.dnn.blobFromImage(
            aligned_face, 1.0/128.0, 
            self.input_size, 
            (127.5, 127.5, 127.5), 
            swapRB=True
        )
        return blob

    def embed(self, aligned_face: np.ndarray) -> np.ndarray:
        """
        Extract normalized embedding from an aligned face.
        :param aligned_face: Aligned 112x112 face image
        :return: 512D normalized numpy array
        """
        blob = self.preprocess(aligned_face)
        outputs = self.model.forward(blob)
        
        # Shape is (1, 512)
        embedding = outputs[0][0]
        
        # L2 Normalize the embedding (Crucial for FAISS cosine similarity)
        norm = np.linalg.norm(embedding)
        if norm < 1e-6:
            logger.warning("Low norm embedding detected.")
            return embedding
            
        embedding = embedding / norm
        
        return embedding

    def embed_multiple(self, aligned_faces: list) -> list:
        """
        Batch extraction (if needed, but usually one by one on Raspberry).
        """
        return [self.embed(face) for face in aligned_faces]

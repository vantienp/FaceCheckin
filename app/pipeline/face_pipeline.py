import numpy as np
from typing import List, Optional
from app.vision.detector import SCRFDDetector
from app.vision.alignment import FaceAligner
from app.ai.liveness import LivenessCheck
from app.ai.embedder import FaceEmbedder
from app.core.types import FaceResult, FaceBox
from app.core.logger import get_logger

logger = get_logger("FacePipeline")

class FacePipeline:
    def __init__(self):
        logger.info("Initializing FacePipeline components...")
        self.detector = SCRFDDetector()
        self.aligner = FaceAligner()
        self.liveness = LivenessCheck()
        self.embedder = FaceEmbedder()
        logger.info("FacePipeline components initialized.")

    def process(self, frame: np.ndarray, only_best: bool = True) -> List[FaceResult]:
        """
        Full processing pipeline for a single frame.
        :param frame: Input image (BGR)
        :param only_best: If True, process only the best face based on detection score/area.
        :return: List of FaceResult objects.
        """
        # 1. Detection
        faces = self.detector.detect(frame)
        if not faces:
            return []

        # 2. Selection (Simple selection if only_best is True)
        if only_best and len(faces) > 1:
            # Select face with largest area * score
            def face_quality(f: FaceBox):
                x1, y1, x2, y2 = f.bbox
                area = (x2 - x1) * (y2 - y1)
                return area * f.score
            faces = [max(faces, key=face_quality)]

        results = []
        for face in faces:
            # 3. Alignment
            aligned_face = self.aligner.align(frame, face.landmark)
            
            # 4. Liveness Check
            is_real = self.liveness.is_real(aligned_face)
            
            # 5. Embedding (Only if real face)
            embedding = None
            if is_real:
                embedding = self.embedder.embed(aligned_face)
                
            results.append(FaceResult(
                bbox=face.bbox,
                embedding=embedding,
                liveness=is_real,
                score=face.score
            ))
            
        return results

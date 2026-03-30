import cv2
import numpy as np
from typing import List, Tuple, Dict
from app.core.onnx_model import OnnxModel
from app.core.types import FaceBox, DetectionResult
from app.core.logger import get_logger
from app.core.config import settings
from app.vision.scrfd_decoder import SCRFDDecoder

logger = get_logger("SCRFDDetector")

class SCRFDDetector:
    """
    SCRFD Face Detector implementation using OnnxModel wrapper.
    Supports multi-scale detection (strides 8, 16, 32) with 5-point landmarks.
    Uses SCRFDDecoder for mathematical decoding.
    """
    def __init__(self, model_path: str = None, conf_thresh: float = None, nms_thresh: float = None):
        if model_path is None:
            model_path = settings.models.detector
        if conf_thresh is None:
            conf_thresh = settings.detection.conf_threshold
        if nms_thresh is None:
            nms_thresh = settings.detection.nms_threshold
            
        self.model = OnnxModel(model_path, num_threads=settings.runtime.num_threads)
        self.conf_thresh = conf_thresh
        self.nms_thresh = nms_thresh
        
        # SCRFD configurations
        self.strides = [8, 16, 32]
        self.input_shape = self.model.get_input_shape() 
        self.input_size = (640, 640) 
        
        # Decoder for raw outputs
        self.decoder = SCRFDDecoder(conf_thresh=self.conf_thresh)

    def preprocess(self, img: np.ndarray) -> Tuple[np.ndarray, float, Tuple[int, int]]:
        """
        Resize image with letterbox to maintain aspect ratio.
        Returns: preprocessed blob, scale factor, and paddings (left, top)
        """
        h_orig, w_orig = img.shape[:2]
        w_target, h_target = self.input_size
        
        scale = min(w_target / w_orig, h_target / h_orig)
        w_new, h_new = int(w_orig * scale), int(h_orig * scale)
        
        img_resized = cv2.resize(img, (w_new, h_new))
        
        pad_w = (w_target - w_new) // 2
        pad_h = (h_target - h_new) // 2
        
        img_input = np.full((h_target, w_target, 3), 127, dtype=np.uint8)
        img_input[pad_h:pad_h+h_new, pad_w:pad_w+w_new, :] = img_resized
        
        # To blob: (1, 3, H, W), RGB, normalized
        blob = cv2.dnn.blobFromImage(img_input, 1.0/128.0, (w_target, h_target), (127.5, 127.5, 127.5), swapRB=True)
        
        return blob, scale, (pad_w, pad_h)

    def detect(self, frame: np.ndarray) -> List[FaceBox]:
        """
        Detect faces in a single frame.
        """
        blob, scale, (pad_w, pad_h) = self.preprocess(frame)
        
        # Inference
        outputs = self.model.forward(blob)
        
        # Map outputs to names for easier access
        output_names = self.model.get_output_names()
        out_dict = {name: out for name, out in zip(output_names, outputs)}
        
        # Use decoder to get raw decoded results
        bboxes_all, scores_all, kpss_all = self.decoder.decode(
            out_dict=out_dict,
            strides=self.strides,
            input_size=self.input_size,
            scale=scale,
            pad_params=(pad_w, pad_h)
        )
            
        if bboxes_all.shape[0] == 0:
            return []
        
        # NMS
        keep = self.nms(bboxes_all, scores_all)
        
        final_faces = []
        for i in keep:
            face = FaceBox(
                bbox=tuple(bboxes_all[i]),
                landmark=kpss_all[i].reshape((5, 2)),
                score=float(scores_all[i])
            )
            final_faces.append(face)
            
        return final_faces

    def nms(self, boxes: np.ndarray, scores: np.ndarray) -> List[int]:
        """Simple Non-Maximum Suppression."""
        x1 = boxes[:, 0]
        y1 = boxes[:, 1]
        x2 = boxes[:, 2]
        y2 = boxes[:, 3]
        
        areas = (x2 - x1 + 1) * (y2 - y1 + 1)
        order = scores.argsort()[::-1]
        
        keep = []
        while order.size > 0:
            i = order[0]
            keep.append(i)
            
            xx1 = np.maximum(x1[i], x1[order[1:]])
            yy1 = np.maximum(y1[i], y1[order[1:]])
            xx2 = np.minimum(x2[i], x2[order[1:]])
            yy2 = np.minimum(y2[i], y2[order[1:]])
            
            w = np.maximum(0.0, xx2 - xx1 + 1)
            h = np.maximum(0.0, yy2 - yy1 + 1)
            inter = w * h
            ovr = inter / (areas[i] + areas[order[1:]] - inter)
            
            inds = np.where(ovr <= self.nms_thresh)[0]
            order = order[inds + 1]
            
        return keep

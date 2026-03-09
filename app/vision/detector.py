import cv2
import numpy as np
from typing import List, Tuple, Dict
from app.core.onnx_model import OnnxModel
from app.core.types import FaceBox, DetectionResult
from app.core.logger import get_logger
from app.configs.setting import settings

logger = get_logger("SCRFDDetector")

class SCRFDDetector:
    """
    SCRFD Face Detector implementation using OnnxModel wrapper.
    Supports multi-scale detection (strides 8, 16, 32) with 5-point landmarks.
    """
    def __init__(self, model_path: str = None, conf_thresh: float = 0.5, nms_thresh: float = 0.4):
        if model_path is None:
            model_path = settings.get("models", "detector")
            
        self.model = OnnxModel(model_path)
        self.conf_thresh = conf_thresh
        self.nms_thresh = nms_thresh
        
        # SCRFD configurations
        self.strides = [8, 16, 32]
        self.input_shape = self.model.get_input_shape() # [?, 3, ?, ?] or [1, 3, 640, 640]
        
        # Default input size if not fixed in model
        self.input_size = (640, 640) 
        
        # Precompute anchor centers if input size is fixed
        self.center_cache = {}

    def _get_anchor_centers(self, height: int, width: int, stride: int) -> np.ndarray:
        key = (height, width, stride)
        if key not in self.center_cache:
            # Generate grid of (x, y) coordinates
            anchor_centers = np.stack(np.mgrid[:height, :width][::-1], axis=-1).astype(np.float32)
            anchor_centers = (anchor_centers * stride).reshape((-1, 2))
            # Two anchors per grid cell for some SCRFD versions, 
            # but usually it's tiled or handled by output shape.
            # For 500m_bnkps, it's 1 anchor per cell per stride in many versions,
            # but let's check the output shape to be sure.
            self.center_cache[key] = anchor_centers
        return self.center_cache[key]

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
        
        bboxes_all = []
        scores_all = []
        kpss_all = []
        
        input_h, input_w = self.input_size
        
        # Decode each stride
        # We assume the standard output order or naming for SCRFD 500m bnkps
        # Names: score_8, bbox_8, kps_8, etc.
        for stride in self.strides:
            score_key = f"score_{stride}"
            bbox_key = f"bbox_{stride}"
            kps_key = f"kps_{stride}"
            
            if score_key not in out_dict:
                # Handle models with different output names (like scrfd_2.5g)
                # This logic might need refinement based on model_detail.md
                continue
                
            scores = out_dict[score_key][0] # Shape (N, 1)
            bboxes = out_dict[bbox_key][0] # Shape (N, 4)
            kpss = out_dict[kps_key][0]    # Shape (N, 10)
            
            # Get anchor centers for this stride
            feat_h, feat_w = input_h // stride, input_w // stride
            anchors = self._get_anchor_centers(feat_h, feat_w, stride)
            
            # Handle multiple anchors per cell (usually 2 for SCRFD 500m bnkps)
            num_anchors = scores.shape[0] // (feat_h * feat_w)
            if num_anchors > 1:
                anchors = np.repeat(anchors, num_anchors, axis=0)

            # Filter by confidence
            pos_inds = np.where(scores >= self.conf_thresh)[0]
            if len(pos_inds) == 0:
                continue
                
            # Select valid detections
            scores = scores[pos_inds]
            bboxes = bboxes[pos_inds] * stride
            kpss = kpss[pos_inds] * stride
            anchors = anchors[pos_inds]
            
            # Decode bboxes: [dx1, dy1, dx2, dy2] -> [x1, y1, x2, y2]
            # Center-based regression
            x1 = anchors[:, 0] - bboxes[:, 0]
            y1 = anchors[:, 1] - bboxes[:, 1]
            x2 = anchors[:, 0] + bboxes[:, 2]
            y2 = anchors[:, 1] + bboxes[:, 3]
            
            # Decode kps: [dx1, dy1, ..., dx5, dy5]
            kps_decoded = np.zeros_like(kpss)
            for i in range(5):
                kps_decoded[:, i*2] = anchors[:, 0] + kpss[:, i*2]
                kps_decoded[:, i*2+1] = anchors[:, 1] + kpss[:, i*2+1]
                
            # Scale back to original frame
            x1 = (x1 - pad_w) / scale
            y1 = (y1 - pad_h) / scale
            x2 = (x2 - pad_w) / scale
            y2 = (y2 - pad_h) / scale
            kps_decoded[:, 0::2] = (kps_decoded[:, 0::2] - pad_w) / scale
            kps_decoded[:, 1::2] = (kps_decoded[:, 1::2] - pad_h) / scale
            
            bboxes_all.append(np.stack([x1, y1, x2, y2], axis=-1))
            scores_all.append(scores)
            kpss_all.append(kps_decoded)
            
        if not bboxes_all:
            return []
            
        bboxes_all = np.vstack(bboxes_all)
        scores_all = np.vstack(scores_all).flatten()
        kpss_all = np.vstack(kpss_all)
        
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

import numpy as np
from typing import List, Tuple, Dict

class SCRFDDecoder:
    """
    Decodes raw SCRFD model outputs into bounding boxes and landmarks.
    Separates the mathematical decoding from the model inference.
    """
    def __init__(self, conf_thresh: float = 0.5):
        self.conf_thresh = conf_thresh
        self.center_cache = {}

    def _get_anchor_centers(self, height: int, width: int, stride: int, num_anchors: int) -> np.ndarray:
        key = (height, width, stride, num_anchors)
        if key not in self.center_cache:
            # Generate grid of (x, y) coordinates
            anchor_centers = np.stack(np.mgrid[:height, :width][::-1], axis=-1).astype(np.float32)
            anchor_centers = (anchor_centers * stride).reshape((-1, 2))
            
            if num_anchors > 1:
                anchor_centers = np.repeat(anchor_centers, num_anchors, axis=0)
                
            self.center_cache[key] = anchor_centers
        return self.center_cache[key]

    def decode_single_stride(
        self, 
        scores: np.ndarray, 
        bboxes: np.ndarray, 
        kpss: np.ndarray, 
        stride: int,
        input_size: Tuple[int, int]
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Decodes output for a specific stride.
        """
        input_h, input_w = input_size
        feat_h, feat_w = input_h // stride, input_w // stride
        
        # Determine number of anchors per cell
        num_anchors = scores.shape[0] // (feat_h * feat_w)
        anchors = self._get_anchor_centers(feat_h, feat_w, stride, num_anchors)

        # Filter by confidence
        pos_inds = np.where(scores >= self.conf_thresh)[0]
        if len(pos_inds) == 0:
            return np.empty((0, 4)), np.empty((0, 1)), np.empty((0, 10))
            
        # Select valid detections
        scores = scores[pos_inds]
        bboxes = bboxes[pos_inds] * stride
        kpss = kpss[pos_inds] * stride
        anchors = anchors[pos_inds]
        
        # Decode bboxes: [dx1, dy1, dx2, dy2] -> [x1, y1, x2, y2]
        x1 = anchors[:, 0] - bboxes[:, 0]
        y1 = anchors[:, 1] - bboxes[:, 1]
        x2 = anchors[:, 0] + bboxes[:, 2]
        y2 = anchors[:, 1] + bboxes[:, 3]
        decoded_bboxes = np.stack([x1, y1, x2, y2], axis=-1)
        
        # Decode kps: [dx1, dy1, ..., dx5, dy5]
        decoded_kpss = np.zeros_like(kpss)
        for i in range(5):
            decoded_kpss[:, i*2] = anchors[:, 0] + kpss[:, i*2]
            decoded_kpss[:, i*2+1] = anchors[:, 1] + kpss[:, i*2+1]
            
        return decoded_bboxes, scores, decoded_kpss

    def decode(
        self, 
        out_dict: Dict[str, np.ndarray], 
        strides: List[int], 
        input_size: Tuple[int, int],
        scale: float,
        pad_params: Tuple[int, int]
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Decodes all strides and applies scaling/padding compensation.
        """
        bboxes_all = []
        scores_all = []
        kpss_all = []
        pad_w, pad_h = pad_params

        for stride in strides:
            score_key = f"score_{stride}"
            bbox_key = f"bbox_{stride}"
            kps_key = f"kps_{stride}"
            
            if score_key not in out_dict:
                continue
                
            scores = out_dict[score_key][0]
            bboxes = out_dict[bbox_key][0]
            kpss = out_dict[kps_key][0]
            
            d_bboxes, d_scores, d_kpss = self.decode_single_stride(
                scores, bboxes, kpss, stride, input_size
            )
            
            if d_bboxes.shape[0] > 0:
                # Scale back to original frame
                d_bboxes[:, [0, 2]] = (d_bboxes[:, [0, 2]] - pad_w) / scale
                d_bboxes[:, [1, 3]] = (d_bboxes[:, [1, 3]] - pad_h) / scale
                d_kpss[:, 0::2] = (d_kpss[:, 0::2] - pad_w) / scale
                d_kpss[:, 1::2] = (d_kpss[:, 1::2] - pad_h) / scale
                
                bboxes_all.append(d_bboxes)
                scores_all.append(d_scores)
                kpss_all.append(d_kpss)
                
        if not bboxes_all:
            return np.empty((0, 4)), np.empty((0,)), np.empty((0, 10))
            
        return (
            np.vstack(bboxes_all), 
            np.vstack(scores_all).flatten(), 
            np.vstack(kpss_all)
        )

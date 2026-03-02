import math
from typing import List, Tuple

import numpy as np

from app.core.types import FaceBox


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def letterbox(image: np.ndarray, target_size: Tuple[int, int]):
    """Resize image to target_size with letterbox (keep aspect, pad).

    Returns: resized_image, (scale, pad_w, pad_h)
    """
    ih, iw = image.shape[:2]
    tw, th = target_size
    # compute scale
    scale = min(tw / iw, th / ih)
    nw = int(iw * scale)
    nh = int(ih * scale)
    resized = np.zeros((th, tw, 3), dtype=image.dtype)
    resized.fill(114)
    img_resized = np.array(__import__('cv2').resize(image, (nw, nh)))
    # center
    pad_w = (tw - nw) // 2
    pad_h = (th - nh) // 2
    resized[pad_h:pad_h + nh, pad_w:pad_w + nw] = img_resized
    return resized, (scale, pad_w, pad_h)


def nms(boxes: np.ndarray, scores: np.ndarray, iou_threshold: float = 0.4) -> List[int]:
    if boxes.size == 0:
        return []
    x1 = boxes[:, 0]
    y1 = boxes[:, 1]
    x2 = boxes[:, 2]
    y2 = boxes[:, 3]

    areas = (x2 - x1 + 1) * (y2 - y1 + 1)
    order = scores.argsort()[::-1]

    keep: List[int] = []
    while order.size > 0:
        i = order[0]
        keep.append(int(i))
        xx1 = np.maximum(x1[i], x1[order[1:]])
        yy1 = np.maximum(y1[i], y1[order[1:]])
        xx2 = np.minimum(x2[i], x2[order[1:]])
        yy2 = np.minimum(y2[i], y2[order[1:]])

        w = np.maximum(0.0, xx2 - xx1 + 1)
        h = np.maximum(0.0, yy2 - yy1 + 1)
        inter = w * h
        iou = inter / (areas[i] + areas[order[1:]] - inter)
        inds = np.where(iou <= iou_threshold)[0]
        order = order[inds + 1]
    return keep


def decode_scrfd(outputs: List[np.ndarray], input_size: Tuple[int, int], original_size: Tuple[int, int],
                  conf_threshold: float = 0.3, iou_threshold: float = 0.4) -> List[FaceBox]:
    """Decode SCRFD outputs into list of FaceBox in original image coordinates.

    Expects outputs in order: [score_8, bbox_8, kps_8, score_16, bbox_16, kps_16, score_32, bbox_32, kps_32]
    """
    strides = [8, 16, 32]
    boxes_all = []
    scores_all = []
    kps_all = []

    in_h, in_w = input_size[1], input_size[0]
    orig_w, orig_h = original_size

    for si, stride in enumerate(strides):
        try:
            score = np.array(outputs[3 * si])
            bbox = np.array(outputs[3 * si + 1])
            kps = np.array(outputs[3 * si + 2])
        except Exception:
            continue

        # reshape handling: try to get HxW
        # score may be (1,1,H,W) or (H,W,1) or (H,W)
        if score.ndim == 4:
            # assume N,C,H,W
            score = score[0, 0]
        elif score.ndim == 3 and score.shape[2] == 1:
            score = score[:, :, 0]

        # bbox may be (1,4,H,W) or (H,W,4)
        if bbox.ndim == 4:
            bbox = bbox[0, :, :, :]
            # bbox now (4,H,W)
            if bbox.shape[0] == 4:
                bbox = bbox.transpose(1, 2, 0)
        elif bbox.ndim == 3 and bbox.shape[0] == 4:
            bbox = bbox.transpose(1, 2, 0)

        # kps similar: (1,10,H,W) or (H,W,10)
        if kps.ndim == 4:
            kps = kps[0, :, :, :]
            if kps.shape[0] == 10:
                kps = kps.transpose(1, 2, 0)
        elif kps.ndim == 3 and kps.shape[0] == 10:
            kps = kps.transpose(1, 2, 0)

        H, W = score.shape[:2]

        # apply sigmoid to scores
        score_map = sigmoid(score)

        # iterate over grid positions where score > conf_threshold
        ys, xs = np.where(score_map > conf_threshold)
        for y, x in zip(ys, xs):
            sc = float(score_map[y, x])
            # center
            x_center = (x + 0.5) * stride
            y_center = (y + 0.5) * stride

            # bbox offsets: dx1, dy1, dx2, dy2
            try:
                dx1, dy1, dx2, dy2 = bbox[y, x, :4]
            except Exception:
                continue

            x1 = x_center - dx1 * stride
            y1 = y_center - dy1 * stride
            x2 = x_center + dx2 * stride
            y2 = y_center + dy2 * stride

            # landmarks: 10 values
            lm = None
            try:
                lm_offsets = kps[y, x, :10]
                lm = np.reshape(lm_offsets, (5, 2))
                lm = lm * stride + np.array([x_center, y_center]) - np.array([0.0, 0.0])
            except Exception:
                lm = np.array([[x1, y1], [x2, y1], [(x1 + x2) / 2, (y1 + y2) / 2], [x1, y2], [x2, y2]])

            boxes_all.append([x1, y1, x2, y2])
            scores_all.append(sc)
            kps_all.append(lm)

    if not boxes_all:
        return []

    # filter out extremely small boxes (likely spurious detections around eyes)
    boxes_np = np.array(boxes_all, dtype=np.float32)
    scores_np = np.array(scores_all, dtype=np.float32)
    kps_arr = kps_all

    # compute minimal box size relative to input image
    inp_w, inp_h = input_size
    min_box = max(4.0, 0.01 * max(inp_w, inp_h))
    ws = boxes_np[:, 2] - boxes_np[:, 0]
    hs = boxes_np[:, 3] - boxes_np[:, 1]
    keep_inds = np.where((ws >= min_box) & (hs >= min_box))[0]
    if keep_inds.size == 0:
        return []

    boxes_np = boxes_np[keep_inds]
    scores_np = scores_np[keep_inds]
    kps_arr = [kps_arr[i] for i in keep_inds]

    keep = nms(boxes_np, scores_np, iou_threshold=iou_threshold)

    results: List[FaceBox] = []
    # need to map from model input coords to original image coords
    # Assume letterbox was used; compute scale and pad from input_size vs original_size
    iw, ih = input_size
    ow, oh = orig_w, orig_h
    scale = min(iw / ow, ih / oh)
    nw = int(ow * scale)
    nh = int(oh * scale)
    pad_w = (iw - nw) / 2.0
    pad_h = (ih - nh) / 2.0

    for idx in keep:
        x1, y1, x2, y2 = boxes_np[int(idx)]
        lm = kps_all[int(idx)]
        # remove padding and scale back to original
        x1 = (x1 - pad_w) / scale
        y1 = (y1 - pad_h) / scale
        x2 = (x2 - pad_w) / scale
        y2 = (y2 - pad_h) / scale

        # clamp to image
        x1 = max(0, min(ow, x1))
        y1 = max(0, min(oh, y1))
        x2 = max(0, min(ow, x2))
        y2 = max(0, min(oh, y2))

        # transform landmarks
        try:
            lm = (lm - np.array([pad_w, pad_h])) / scale
            lm = lm.astype(np.float32)
        except Exception:
            lm = np.array([[x1, y1], [x2, y1], [(x1 + x2) / 2, (y1 + y2) / 2], [x1, y2], [x2, y2]])

        results.append(FaceBox(bbox=(int(x1), int(y1), int(x2), int(y2)), landmark=lm, score=float(scores_np[int(idx)])))

    return results

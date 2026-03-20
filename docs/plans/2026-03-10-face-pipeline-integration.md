# Face Pipeline Integration Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Triển khai lớp `FacePipeline` để tích hợp toàn bộ quy trình xử lý khuôn mặt: Phát hiện (Detect) -> Căn chỉnh (Align) -> Kiểm tra sự sống (Liveness) -> Trích xuất đặc trưng (Embedding).

**Architecture:** Sử dụng kiến trúc Pipeline. `FacePipeline` sẽ sở hữu các instance của `SCRFDDetector`, `FaceAligner`, `LivenessCheck`, và `FaceEmbedder`. Pipeline có thể xử lý một hoặc nhiều khuôn mặt trong một frame tùy theo yêu cầu.

**Tech Stack:** Python 3.11, OpenCV, NumPy, ONNX Runtime (thông qua các module hiện có).

---

### Task 1: Triển khai FacePipeline Class

**Files:**
- Create: `app/pipeline/face_pipeline.py`

**Step 1: Định nghĩa lớp FacePipeline**

```python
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
```

**Step 2: Commit**

```bash
git add app/pipeline/face_pipeline.py
git commit -m "feat(pipeline): implement FacePipeline integration"
```

---

### Task 2: Xác minh (Verification)

**Files:**
- Create: `test_pipeline.py`

**Step 1: Viết script test tích hợp toàn bộ pipeline**

```python
import cv2
import time
import numpy as np
from app.pipeline.face_pipeline import FacePipeline
from app.capture.camera_service import CameraService

def test_pipeline():
    print("Starting Pipeline Integration Test...")
    pipeline = FacePipeline()
    camera = CameraService()
    camera.start()
    
    time.sleep(1) # Wait for camera to stabilize
    
    try:
        print("Capturing frame for processing...")
        frame = camera.get_frame()
        if frame is None:
            print("Failed to capture frame.")
            return

        start_time = time.time()
        results = pipeline.process(frame)
        end_time = time.time()
        
        print(f"Pipeline processed in {(end_time - start_time)*1000:.2f} ms")
        print(f"Detected {len(results)} face(s)")
        
        for i, res in enumerate(results):
            print(f"Face {i+1}:")
            print(f"  BBox: {res.bbox}")
            print(f"  Liveness: {res.liveness}")
            if res.embedding is not None:
                print(f"  Embedding Norm: {np.linalg.norm(res.embedding):.4f}")
                print(f"  Embedding Shape: {res.embedding.shape}")
            else:
                print("  Embedding: None (Face might be fake)")

    finally:
        camera.stop()
        print("Test completed.")

if __name__ == "__main__":
    test_pipeline()
```

**Step 2: Chạy test và xác minh**

Run: `python test_pipeline.py`
Expected: 
- Pipeline khởi tạo thành công.
- Thời gian xử lý ổn định (Dưới 200-300ms trên laptop).
- Kết quả trả về `FaceResult` hợp lệ.

**Step 3: Commit**

```bash
git add test_pipeline.py
git commit -m "test(pipeline): add integration test for FacePipeline"
```

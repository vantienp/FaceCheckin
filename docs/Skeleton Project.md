# PROJECT STRUCTURE

```
INTERNAL_CHECKIN/
│
├── app/
│   ├── main.py
│   │
│   ├── config/
│   │   ├── settings.py
│   │   └── config.yaml
│   │
│   ├── core/
│   │   ├── onnx_model.py
│   │   ├── logger.py
│   │   └── types.py
│   │
│   ├── capture/
│   │   └── laptop_camera.py
│   │
│   ├── vision/
│   │   ├── face_detector.py
│   │   ├── face_aligner.py
│   │   └── tracker.py
│   │
│   ├── ai/
│   │   ├── liveness.py
│   │   └── embedder.py
│   │
│   ├── pipeline/
│   │   └── face_pipeline.py
│   │
│   ├── recognition/
│   │   ├── embedding_db.py
│   │   └── matcher.py
│   │
│   ├── services/
│   │   ├── enrollment_service.py
│   │   ├── checkin_service.py
│   │   └── anti_spam.py
│   │
│   ├── integration/
│   │   └── is_api_client.py
│   │
│   └── utils/
│       ├── image_ops.py
│       └── profiler.py
│
├── models/
│   ├── scrfd_500m.onnx
│   ├── minifasnet.onnx
│   └── mobilefacenet.onnx
│
├── data/
│   ├── embeddings.pkl
│   └── logs/
│
├── scripts/
│   └── benchmark.py
│
├── tests/
├── requirements.txt
└── README.md
```

# ⚙️ CONFIGURATION SYSTEM

## config.yaml

```yaml
runtime:
  num_threads: 4

models:
  detector: models/scrfd_500m.onnx
  liveness: models/minifasnet.onnx
  embedder: models/mobilefacenet.onnx

recognition:
  similarity_threshold: 0.45

checkin:
  anti_spam_seconds: 60

camera:
  width: 1280
  height: 720
```

---

## settings.py

```Python
import yaml
from pathlib import Path

class Settings:
    def __init__(self, path="app/config/config.yaml"):
        with open(Path(path)) as f:
            self.data = yaml.safe_load(f)

    def get(self, *keys):
        value = self.data
        for k in keys:
            value = value[k]
        return value

settings = Settings()
```

---

# 🧠 CORE LAYER

## core/types.py

```Python

from dataclasses import dataclass
import numpy as np

@dataclass
class FaceBox:
    bbox: tuple
    landmark: np.ndarray
    score: float

@dataclass
class FaceResult:
    bbox: tuple
    embedding: np.ndarray | None
    liveness: bool
    tracker_id: int | None

```

---

## core/onnx_model.py

```python
import onnxruntime as ort

class OnnxModel:
    def __init__(self, model_path: str, num_threads: int = 4):
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = num_threads
        self.session = ort.InferenceSession(
            model_path,
            providers=["CPUExecutionProvider"],
            sess_options=opts
        )
        self.input_name = self.session.get_inputs()[0].name

    def infer(self, input_tensor):
        return self.session.run(None, {self.input_name: input_tensor})

```

👉 Đây là abstraction quan trọng nhất cho portability sang Raspberry.

---

# 👁️ VISION MODULE

## face_detector.py

```Python
import numpy as np
from app.core.types import FaceBox

class FaceDetector:
    def __init__(self, model):
        self.model = model

    def detect(self, frame: np.ndarray) -> list[FaceBox]:
        # preprocess
        # infer
        # decode bbox + landmark
        return []

```

---

## face_aligner.py

```python
def align_face(image, landmark):
    # affine transform
    return image

```

---

# 🤖 AI MODULE

## liveness.py

```python
class LivenessChecker:
    def __init__(self, model):
        self.model = model

    def is_real(self, face_crop):
        return True
```

---

## embedder.py

```python
import numpy as np

class FaceEmbedder:
    def __init__(self, model):
        self.model = model

    def embed(self, face):
        vec = np.zeros(512)
        return vec / np.linalg.norm(vec)
```

---

# 🔄 PIPELINE LAYER

## face_pipeline.py

```python
from app.core.types import FaceResult

class FacePipeline:
    def __init__(self, detector, aligner, liveness, embedder):
        self.detector = detector
        self.aligner = aligner
        self.liveness = liveness
        self.embedder = embedder

    def process(self, frame):
        faces = self.detector.detect(frame)
        results = []

        for face in faces:
            crop = frame
            aligned = self.aligner(crop, face.landmark)
            real = self.liveness.is_real(aligned)

            embedding = None
            if real:
                embedding = self.embedder.embed(aligned)

            results.append(
                FaceResult(face.bbox, embedding, real, None)
            )

        return results
```

👉 Đây là module dùng chung cho enrollment + checkin.

---

# 🧬 RECOGNITION LAYER

## embedding_db.py

```python
import numpy as np
import pickle

class EmbeddingDB:
    def __init__(self, path="data/embeddings.pkl"):
        self.path = path
        self.data = {}

    def load(self):
        try:
            with open(self.path, "rb") as f:
                self.data = pickle.load(f)
        except:
            self.data = {}

    def save(self):
        with open(self.path, "wb") as f:
            pickle.dump(self.data, f)

    def add(self, employee_id, vector):
        self.data[employee_id] = vector
        self.save()

    def search(self, vector):
        best_id = None
        best_score = -1

        for eid, v in self.data.items():
            score = np.dot(vector, v)
            if score > best_score:
                best_score = score
                best_id = eid

        return best_id, best_score
```

# 🧩 SERVICES LAYER

## enrollment_service.py

```python
class EnrollmentService:
    def __init__(self, pipeline, db):
        self.pipeline = pipeline
        self.db = db

    def enroll(self, employee_id, frame):
        results = self.pipeline.process(frame)
        if not results:
            return False

        embedding = results[0].embedding
        self.db.add(employee_id, embedding)
        return True
```

---

## checkin_service.py

```python
class CheckinService:
    def __init__(self, pipeline, db, gate):
        self.pipeline = pipeline
        self.db = db
        self.gate = gate

    def process(self, frame):
        results = self.pipeline.process(frame)

        for r in results:
            if r.embedding is None:
                continue

            eid, score = self.db.search(r.embedding)
            if eid:
                print("CHECKIN:", eid)
```

---

# 📷 CAMERA WRAPPER (LAPTOP)

```python
import cv2

class LaptopCamera:
    def __init__(self, width=1280, height=720):
        self.cap = cv2.VideoCapture(0)
        self.cap.set(3, width)
        self.cap.set(4, height)

    def read(self):
        _, frame = self.cap.read()
        return frame
```

---

# 🚀 ENTRY POINT

## main.py

```python
from app.capture.laptop_camera import LaptopCamera
from app.pipeline.face_pipeline import FacePipeline
from app.recognition.embedding_db import EmbeddingDB

def main():
    camera = LaptopCamera()
    db = EmbeddingDB()
    db.load()

    # TODO: init models
    pipeline = FacePipeline(None, None, None, None)

    while True:
        frame = camera.read()
        results = pipeline.process(frame)
        print(results)

if __name__ == "__main__":
    main()
```

---

# 📦 REQUIREMENTS

```
onnxruntime
opencv-python
numpy
pyyaml
```

---

# 🧑‍💻 DEVELOPMENT RULES CHO TEAM

### Rule 1 --- Không gọi ONNX trực tiếp ngoài OnnxModel

👉 đảm bảo portability Raspberry

### Rule 2 --- Không business logic trong pipeline

👉 pipeline chỉ xử lý AI

### Rule 3 --- Tất cả threshold nằm trong config.yaml

### Rule 4 --- Mọi module phải test bằng ảnh tĩnh trước realtime

### Rule 5 --- Không dùng GPU

---

# 🎯 Sau skeleton này team dev làm gì tiếp?

Thứ tự code ngay:

1️⃣ implement FaceDetector\
2️⃣ implement FaceAligner\
3️⃣ implement Embedder\
4️⃣ chạy inference từ ảnh\
5️⃣ hoàn thành Enrollment\
6️⃣ build Checkin realtime

# INTERNAL CHECKIN --- PROJECT SKELETON (DEV GUIDE)

Tài liệu này mô tả **kiến trúc chuẩn của hệ thống Face Checkin** để dev mới có thể hiểu nhanh và implement đúng thứ tự.

---

# 1️⃣ SYSTEM OVERVIEW

Hệ thống Face Checkin hoạt động theo pipeline:

```
Camera
   ↓
Face Detector (SCRFD)
   ↓
Face Selector
   ↓
Face Alignment
   ↓
Liveness Check
   ↓
Face Embedding
   ↓
Vector Search (FAISS)
   ↓
Employee Lookup (SQLite)
   ↓
Checkin Log
```

Pipeline này được implement trong:

FacePipeline.process(frame)

---

# 2️⃣ RUNTIME FLOW

Flow runtime của ứng dụng:

```
main.py
   ↓
Camera.read()
   ↓
FacePipeline.process()
   ↓
CheckinService.process()\
   ↓
VectorDB.search()
   ↓
SQLite lookup
   ↓
Checkin log
```

---

# 3️⃣ PROJECT STRUCTURE

```
INTERNAL_CHECKIN/
│
├── app/
│   ├── main.py
│   ├── config/
│   │   ├── settings.py
│   │   └── config.yaml
│   ├── core/
│   │   ├── onnx_model.py
│   │   ├── logger.py
│   │   └── types.py
│   ├── capture/
│   │   └── laptop_camera.py
│   ├── vision/
│   │   ├── face_detector.py
│   │   ├── face_selector.py
│   │   ├── face_aligner.py
│   │   └── tracker.py
│   ├── ai/
│   │   ├── liveness.py
│   │   └── embedder.py
│   ├── pipeline/
│   │   └── face_pipeline.py
│   ├── recognition/
│   │   ├── vector_index.py
│   │   ├── embedding_db.py
│   │   └── matcher.py
│   ├── insigntface/  # code reference in InsightFace repo
│   │   ├── arcface_onnx.py
│   │   ├── face_align.py
│   │   ├── model_store.py
│   │   ├── retinaface.py
│   │   ├── scrfd.py
│   │   └── transform.py
│   ├── storage/
│   │   ├── sqlite_db.py
│   │   ├── employee_repo.py
│   │   └── checkin_repo.py
│   ├── services/
│   │   ├── enrollment_service.py
│   │   ├── checkin_service.py
│   │   └── anti_spam.py
│   ├── integration/
│   │   └── is_api_client.py
│   └── utils/
│       ├── image_ops.py
│       └── profiler.py
├── models/
│   ├── scrfd_500m.onnx
│   ├── minifasnet.onnx
│   └── mobilefacenet.onnx
├── data/
│   ├── faiss.index
│   ├── id_map.pkl
│   ├── app.db
│   └── logs/
├── scripts/
├── tests/
└── requirements.txt
```

---

# 4️⃣ CONFIGURATION SYSTEM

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
  embedding_dim: 512

camera:
  width: 1280
  height: 720

storage:
  faiss_index: data/faiss.index
  id_map: data/id_map.pkl
  sqlite_path: data/app.db
```

---

# 5️⃣ CORE LAYER

## types.py

Định nghĩa các data structure dùng toàn hệ thống.

```python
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

## onnx_model.py

Wrapper để chạy ONNX model.

```python
class OnnxModel:

    def __init__(self, model_path, num_threads=4):
        ...
```

Rule:

```
Không gọi ONNX trực tiếp ngoài module này
```

---

# 6️⃣ VISION MODULE

## face_detector.py

SCRFD inference + decode.

```
frame
  ↓
model infer
  ↓
decode bbox + landmark
```

Output:

```
list[FaceBox]
```

---

## face_selector.py

Chọn face tốt nhất trong frame.

Tiêu chí:

```
quality = area_ratio × detection_score
```

---

## face_aligner.py

5-point landmark alignment.

```
landmarks
   ↓
affine transform
   ↓
112x112 face
```

---

# 7️⃣ AI MODULE

## liveness.py

Kiểm tra face thật hay ảnh/video.

```
aligned face
  ↓
model infer
  ↓
True / False
```

---

## embedder.py

Sinh vector nhận diện.

```
112x112 face
   ↓
MobileFaceNet
   ↓
512-d embedding
```

Rule:

```
vector phải được normalize
```

---

# 8️⃣ PIPELINE LAYER

Module quan trọng nhất.

## face_pipeline.py

```python
class FacePipeline:

    def process(self, frame):

        faces = detector.detect(frame)

        best_face = selector.select(faces)

        aligned = aligner.align(frame, best_face.landmark)

        real = liveness.is_real(aligned)

        if real:
            embedding = embedder.embed(aligned)

        return FaceResult(...)
```

Pipeline này dùng cho:

```
Enrollment
Checkin
```

---

# 9️⃣ RECOGNITION LAYER (VECTOR DB)

FAISS dùng để lưu embedding.

## vector_index.py

Wrapper cho FAISS.

```
add(vector, id)
search(vector)
```

Vector luôn phải normalize.

---

## embedding_db.py

High level API cho services.

```
add(employee_id, vector)
search(vector)
```

---

# 🔟 METADATA STORAGE (SQLite)

SQLite lưu thông tin nhân viên và log checkin.

Tables:

```
employees
checkin_logs
```

---

## employee_repo.py

```
add employee
get employee
exists
```

---

## checkin_repo.py

```
log checkin
get history
```

---

# 11️⃣ SERVICE LAYER

Service chứa **business logic**.

---

## enrollment_service.py

Flow:

```
capture frames
   ↓
pipeline
   ↓
average embedding
   ↓
FAISS add
   ↓
SQLite add employee
```

---

## checkin_service.py

Flow:

```
frame
 ↓
pipeline
 ↓
vector search
 ↓
employee lookup
 ↓
log checkin
```

---

# 12️⃣ CAMERA MODULE

## laptop_camera.py

Wrapper cho OpenCV camera.

```python
class LaptopCamera:

    def read(self):
        return frame
```

---

# 13️⃣ ENTRY POINT

## main.py

```python
def main():

    camera = LaptopCamera()

    pipeline = FacePipeline(...)

    checkin = CheckinService(...)

    while True:

        frame = camera.read()

        checkin.process(frame)
```

---

# 14️⃣ DEVELOPMENT ORDER (QUAN TRỌNG)

Dev phải implement theo thứ tự:

```
1. OnnxModel
2. FaceDetector
3. FaceAligner
4. Embedder
5. FacePipeline
6. VectorDB (FAISS)
7. SQLite storage
8. EnrollmentService
9. CheckinService
10. Camera integration
```

Không làm đúng thứ tự sẽ khó debug.

---

# 15️⃣ DEVELOPMENT RULES

### Rule 1

Không gọi ONNX ngoài `core/onnx_model.py`.

---

### Rule 2

Pipeline chỉ xử lý AI.

Không chứa business logic.

---

### Rule 3

Tất cả threshold nằm trong `config.yaml`.

---

### Rule 4

Test từng module bằng **ảnh tĩnh trước realtime**.

---

### Rule 5

Không thêm dependency nặng.

Target device:

```
Raspberry Pi
CPU only
```

---

# 🎯 KẾT QUẢ

Sau khi reorganize skeleton:

Dev mới đọc tài liệu sẽ hiểu ngay:

```
Camera
 → Detector
 → Align
 → Embed
 → FAISS
 → SQLite
 → Checkin
```

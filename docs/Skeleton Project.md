# INTERNAL CHECKIN – SYSTEM SKELETON (DEVELOPER GUIDE)

Tài liệu này mô tả **kiến trúc code + flow xử lý của hệ thống Face Recognition Checkin**.

Thiết kế theo **pipeline architecture**:

```
Camera
   ↓
Face Detection
   ↓
Face Alignment
   ↓
Liveness Check
   ↓
Face Embedding
   ↓
Face Recognition
   ↓
Checkin / Enrollment Service
   ↓
External API / UI
```

---

# 1. PROJECT STRUCTURE

```
INTERNAL_CHECKIN/

app/
│
├── main.py                     # Entry point
│
├── config/                     # Cấu hình hệ thống
│   ├── settings.py
│   └── config.yaml
│
├── core/                       # Core abstraction (không phụ thuộc business logic)
│   ├── onnx_model.py
│   ├── logger.py
│   └── types.py
│
├── capture/                    # Camera input
│   └── laptop_camera.py
│
├── vision/                     # Computer Vision layer
│   ├── face_detector.py
│   ├── face_aligner.py
│   └── tracker.py
│
├── ai/                         # AI inference layer
│   ├── liveness.py
│   └── embedder.py
│
├── pipeline/                   # Main processing pipeline
│   └── face_pipeline.py
│
├── recognition/                # Face recognition
│   ├── embedding_db.py
│   ├── vector_index.py
│   └── matcher.py
│
├── services/                   # Business logic
│   ├── enrollment_service.py
│   ├── checkin_service.py
│   └── anti_spam.py
│
├── integration/                # External API
│   └── is_api_client.py
│
└── utils/                      # Helper utilities
    ├── image_ops.py
    └── profiler.py

models/
├── scrfd_500m.onnx
├── minifasnet.onnx
└── mobilefacenet.onnx

data/
├── embeddings.pkl
├── faiss.index
├── id_map.pkl
└── logs/

scripts/
└── benchmark.py

tests/

requirements.txt
README.md
```

---

# 2. CONFIGURATION SYSTEM

## config.yaml

Tất cả config runtime nằm trong file này.

```
runtime:
  num_threads: 4

models:
  detector: models/scrfd_500m.onnx
  liveness: models/minifasnet.onnx
  embedder: models/mobilefacenet.onnx

recognition:
  similarity_threshold: 0.45
  embedding_dim: 512

storage:
  faiss_index: data/faiss.index
  id_map: data/id_map.pkl

checkin:
  anti_spam_seconds: 60

camera:
  width: 1280
  height: 720
```

---

## settings.py

Wrapper để đọc config.

```python
class Settings:
    def get(self, *keys):
        ...
```

Usage:

```
settings.get("models", "detector")
```

---

# 3. CORE LAYER

Core layer chứa **abstraction chung cho toàn bộ hệ thống**.

## core/types.py

Các kiểu dữ liệu chính.

```
FaceBox
    bbox
    landmark
    score

FaceResult
    bbox
    embedding
    liveness
    tracker_id
```

---

## core/onnx_model.py

Wrapper cho ONNXRuntime.

Mục tiêu:

- dễ thay đổi CPU / GPU
- dễ port sang Raspberry Pi

```
class OnnxModel
```

---

# 4. CAMERA INPUT

## capture/laptop_camera.py

Wrapper camera OpenCV.

```
Camera.read() → frame
```

Output:

```
frame (numpy array)
```

---

# 5. VISION MODULE

Xử lý **computer vision trước khi AI inference**.

## face_detector.py

Model:

```
SCRFD 500M
```

Output:

```
FaceBox[]
```

Bao gồm:

```
bbox
landmark
score
```

---

## face_aligner.py

Chuẩn hóa khuôn mặt:

```
landmark → affine transform → aligned face
```

Output size thường:

```
112 x 112
```

---

## tracker.py

Dùng khi cần:

- theo dõi nhiều khuôn mặt
- tránh checkin lặp

---

# 6. AI MODULE

## liveness.py

Model:

```
MiniFASNet
```

Phân biệt:

```
real face
spoof (ảnh / video)
```

Output:

```
True / False
```

---

## embedder.py

Model:

```
MobileFaceNet
```

Input:

```
112x112 aligned face
```

Output:

```
512-d embedding vector
```

Chuẩn hóa:

```
vector / ||vector||
```

---

# 7. FACE PIPELINE

File:

```
pipeline/face_pipeline.py
```

Pipeline xử lý chính.

```
frame
  ↓
detect faces
  ↓
align face
  ↓
liveness check
  ↓
embedding
```

Output:

```
FaceResult[]
```

Pipeline này **dùng chung cho**

```
Enrollment
Checkin
```

---

# 8. RECOGNITION LAYER

## embedding_db.py

Database embedding đơn giản.

Lưu:

```
employee_id → embedding
```

Search:

```
cosine similarity
```

---

## vector_index.py (FAISS)

Dùng khi database lớn.

Ưu điểm:

```
search O(log n)
thay vì O(n)
```

Index:

```
FAISS IndexFlatIP
```

---

# 9. BUSINESS SERVICES

## enrollment_service.py

Đăng ký khuôn mặt.

Flow:

```
frame
 ↓
pipeline
 ↓
embedding
 ↓
save DB
```

---

## checkin_service.py

Checkin nhân viên.

Flow:

```
frame
 ↓
pipeline
 ↓
embedding
 ↓
search DB
 ↓
check similarity threshold
 ↓
check anti-spam
 ↓
call API
```

---

## anti_spam.py

Tránh checkin liên tục.

Ví dụ:

```
same user
within 60 seconds
→ ignore
```

---

# 10. INTEGRATION

## is_api_client.py

Gửi dữ liệu sang hệ thống bên ngoài.

Ví dụ:

```
POST /checkin
{
   employee_id
   timestamp
}
```

---

# 11. MAIN APPLICATION

File:

```
main.py
```

Flow runtime:

```
init config
init models
init pipeline
init services
start camera loop
```

Example:

```
while True:

    frame = camera.read()

    results = pipeline.process(frame)

    checkin_service.process(frame)
```

---

# 12. MODELS

```
scrfd_500m.onnx      → face detection
minifasnet.onnx      → liveness detection
mobilefacenet.onnx   → face embedding
```

---

# 13. DATA STORAGE

```
data/

embeddings.pkl
faiss.index
id_map.pkl
logs/
```

---

# 14. PERFORMANCE NOTES

Khuyến nghị:

```
camera thread
AI pipeline thread
UI thread
```

để tránh lag UI.

---

# 15. DEVELOPMENT ORDER (IMPORTANT)

Dev mới nên implement theo thứ tự sau:

1️⃣ camera
2️⃣ face detector
3️⃣ face aligner
4️⃣ embedder
5️⃣ embedding db
6️⃣ face pipeline
7️⃣ enrollment service
8️⃣ checkin service
9️⃣ FAISS optimization
10️⃣ API integration

---

END

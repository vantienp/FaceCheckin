# Hướng dẫn sử dụng và “borrow code” từ InsightFace cho Face Recognition trên Raspberry

## 1. Mục tiêu của tài liệu

Tài liệu này hướng dẫn cách **tận dụng (copy và chỉnh sửa) các thành phần cần thiết từ InsightFace** để xây dựng pipeline nhận diện khuôn mặt **nhẹ và tối ưu cho Raspberry Pi**.

Thay vì cài trực tiếp toàn bộ thư viện:

```
pip install insightface
```

chúng ta **chỉ lấy những phần cần thiết từ source code của InsightFace**, giúp:

- giảm RAM usage
- giảm dependency
- kiểm soát pipeline
- tối ưu cho Raspberry
- dễ debug hơn

Repository gốc:

https://github.com/deepinsight/insightface

---

# 2. Pipeline chuẩn cho project

Pipeline nhận diện khuôn mặt được khuyến nghị:

```
Camera Frame
    ↓
Face Detection (RetinaFace)
    ↓
Face Landmark
    ↓
Face Alignment
    ↓
Face Embedding (ArcFace)
    ↓
Vector Search (FAISS)
    ↓
Metadata (SQLite)
```

Chúng ta **chỉ cần 3 thành phần từ InsightFace**:

```
RetinaFace detector
Face alignment
ArcFace embedding
```

KHÔNG cần:

```
Age / Gender model
Attribute model
Model zoo loader
FaceAnalysis pipeline
Dataset utilities
Training code
```

---

# 3. Cấu trúc module khuyến nghị

Trong project skeleton, tạo module:

```
face_engine/
│
├── detector.py
├── aligner.py
├── embedder.py
│
└── models/
    ├── retinaface.onnx
    └── arcface.onnx
```

---

# 4. Thành phần cần copy từ InsightFace

## 4.1 Face Alignment

File cần tham khảo:

```
insightface/utils/face_align.py
```

Chức năng:

```
- transform face
- warp affine
- chuẩn hóa khuôn mặt trước khi embedding
```

Các function cần giữ:

```
estimate_norm()
norm_crop()
```

Ví dụ interface:

```python
def align_face(image, landmark):
    aligned = norm_crop(image, landmark)
    return aligned
```

Alignment rất quan trọng vì **ArcFace yêu cầu face được căn chỉnh đúng landmark**.

---

# 4.2 Similarity Transform

File cần tham khảo:

```
insightface/utils/transform.py
```

Chức năng:

```
tính transformation matrix
```

Function thường dùng:

```
similarity_transform()
```

Module aligner sẽ sử dụng transform này.

---

# 4.3 RetinaFace Detector

File tham khảo:

```
insightface/model_zoo/retinaface.py
```

Cần chỉnh sửa để:

- load ONNX trực tiếp
- bỏ model zoo loader
- giữ logic decode bbox

Module detector nên có dạng:

```
detector.py
```

Ví dụ interface:

```python
class FaceDetector:

    def __init__(self, model_path):
        self.session = onnxruntime.InferenceSession(model_path)

    def detect(self, image):
        """
        return:
            bbox
            landmark
        """
```

Output mong muốn:

```
[
  {
    bbox: [x1,y1,x2,y2],
    landmark: [[x,y] x5],
    score: float
  }
]
```

---

# 4.4 ArcFace Embedding

File tham khảo:

```
insightface/model_zoo/arcface_onnx.py
```

Module embedder:

```
embedder.py
```

Ví dụ:

```python
class FaceEmbedder:

    def __init__(self, model_path):
        self.session = onnxruntime.InferenceSession(model_path)

    def get_embedding(self, aligned_face):
        embedding = self.session.run(...)
        return embedding
```

Embedding output:

```
512 dimension vector
```

Sau đó cần normalize:

```python
embedding = embedding / np.linalg.norm(embedding)
```

---

# 5. Model cần dùng

Khuyến nghị model nhẹ cho Raspberry:

### RetinaFace

```
retinaface_mnet025
```

Ưu điểm:

- nhẹ
- detect nhanh
- phù hợp CPU

---

### ArcFace

```
glint360k_r100
hoặc
mobilefacenet
```

Khuyến nghị Raspberry:

```
mobilefacenet
```

---

# 6. Flow xử lý trong hệ thống

Ví dụ pipeline trong service:

```python
frame
 ↓
faces = detector.detect(frame)

for face in faces:

    aligned = aligner.align(frame, face.landmark)

    embedding = embedder.get_embedding(aligned)

    result = faiss.search(embedding)

    if result.score > threshold:
        checkin(employee_id)
```

---

# 7. Ngưỡng nhận diện (threshold)

Khuyến nghị:

```
cosine similarity > 0.45
```

hoặc

```
distance < 0.8
```

Cần test thực tế để tinh chỉnh.

---

# 8. Tối ưu cho Raspberry

## Resize input

Trước khi detect:

```
frame → resize 320 hoặc 480
```

Giảm compute.

---

## Limit số face

Chỉ xử lý:

```
largest face
```

Nếu hệ thống checkin.

---

## Load model một lần

Không load model mỗi frame.

Sai:

```
detect()
    load_model()
```

Đúng:

```
init
    load_model()

runtime
    detect()
```

---

# 9. Các lỗi thường gặp

## detect ra nhiều bbox nhỏ

Nguyên nhân:

```
NMS threshold sai
conf threshold thấp
```

Khuyến nghị:

```
conf > 0.8
```

---

##

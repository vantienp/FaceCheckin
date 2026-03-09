# Using Selected Components from InsightFace (Development Guide)

Tài liệu này hướng dẫn cách **tận dụng một số thành phần từ InsightFace** để tăng tốc phát triển hệ thống Face Recognition, nhưng **không phụ thuộc hoàn toàn vào thư viện InsightFace**.

Mục tiêu:

- Reuse các phần **đã được tối ưu và kiểm chứng**
- Giữ **pipeline và architecture riêng của hệ thống**
- Dễ **tối ưu hiệu năng và debug**

---

# 1. Nguyên tắc sử dụng InsightFace

Không sử dụng InsightFace như một **pipeline đóng gói sẵn**.

❌ Không dùng:

```
FaceAnalysis()
```

Vì class này bundle toàn bộ:

```
detector
alignment
embedding
attributes
```

Điều này khiến:

- khó tối ưu performance
- khó thay đổi model
- khó debug pipeline

Thay vào đó chỉ **mượn các module nhỏ**:

```
SCRFD postprocess
Face alignment
Embedding normalization
```

---

# 2. Các thành phần nên reuse

## 2.1 SCRFD Face Detection Postprocess

InsightFace là tác giả của model SCRFD nên code xử lý output rất chuẩn.

Nguồn:

```
insightface/detection/scrfd/
```

Các file nên tham khảo hoặc copy:

```
scrfd.py
scrfd_postprocess.py
```

Các chức năng quan trọng:

```
decode bounding box
decode facial landmarks
non-maximum suppression (NMS)
scale bounding boxes về kích thước frame
```

Output chuẩn:

```
faces = [
  {
    bbox: [x1, y1, x2, y2],
    kps: [[x,y] * 5],
    score: 0.98
  }
]
```

Trong pipeline của hệ thống, module này sẽ nằm tại:

```
vision/face_detector.py
```

---

## 2.2 Face Alignment (Highly Recommended)

Alignment giúp chuẩn hóa khuôn mặt trước khi đưa vào embedding model.

InsightFace có implementation rất chuẩn.

Nguồn:

```
insightface/utils/face_align.py
```

Function quan trọng:

```
norm_crop()
```

Input:

```
image
landmark (5 điểm)
```

Output:

```
112 x 112 aligned face
```

Đây là kích thước chuẩn cho:

```
ArcFace
MobileFaceNet
```

Module này nên đặt trong hệ thống:

```
vision/face_aligner.py
```

---

## 2.3 Embedding Normalization

Embedding cần được chuẩn hóa để cosine similarity hoạt động đúng.

Code chuẩn từ InsightFace:

```
embedding = embedding / np.linalg.norm(embedding)
```

Module này nên nằm tại:

```
ai/embedder.py
```

Sau khi model MobileFaceNet hoặc ArcFace chạy xong.

---

# 3. Pipeline đề xuất

Pipeline sau khi tích hợp các thành phần từ InsightFace:

```
Camera
   ↓
SCRFD Detector
   ↓
Select Best Face
   ↓
Face Alignment
   ↓
Liveness Detection
   ↓
Face Embedding
   ↓
Vector Search
```

---

# 4. Chọn khuôn mặt tốt nhất trong frame

Nếu nhiều khuôn mặt được detect, cần chọn khuôn mặt phù hợp nhất.

Tiêu chí gợi ý:

```
detection score
bounding box area
distance from image center
```

Ví dụ:

```
face_score =
    0.5 * detection_score +
    0.3 * area_score +
    0.2 * center_score
```

Sau đó chọn:

```
best_face = max(faces, key=lambda f: face_score)
```

Điều này giúp:

- tránh chọn người đứng xa
- tránh background face
- tăng độ ổn định khi checkin

---

# 5. Cấu trúc thư mục đề xuất

```
app/

vision/
    face_detector.py
    face_aligner.py

ai/
    embedder.py
    liveness.py

pipeline/
    face_pipeline.py
```

---

# 6. Những phần KHÔNG nên sử dụng từ InsightFace

Không copy hoặc sử dụng trực tiếp:

```
insightface/app/face_analysis.py
```

vì đây là pipeline đóng gói.

Không cần dùng:

```
recognition/arcface_torch/
```

vì đây là code training model.

---

# 7. Quy trình phát triển

Thứ tự implement được khuyến nghị:

1. SCRFD detector
2. face alignment
3. embedding model
4. embedding normalization
5. vector search
6. liveness detection
7. full pipeline integration

---

# 8. Lợi ích của phương pháp này

So với dùng InsightFace trực tiếp:

Ưu điểm:

```
pipeline modular
tối ưu CPU/GPU dễ hơn
debug đơn giản
dễ thay model
```

Đồng thời vẫn tận dụng:

```
SCRFD
alignment algorithm
embedding chuẩn
```

---

# 9. Tài liệu tham khảo

InsightFace repository:

https://github.com/deepinsight/insightface

Các thư mục quan trọng:

```
insightface/detection/scrfd
insightface/utils/face_align.py
insightface/model_zoo
```

---

END

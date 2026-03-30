# Multi-Pose Face Enrollment Guide

**Internal Check-in System – Face Recognition**

---

# 1. Mục tiêu

Tài liệu này mô tả cách **đăng ký khuôn mặt nhân viên bằng nhiều góc mặt (multi-pose enrollment)** nhằm tăng độ chính xác của hệ thống nhận diện khuôn mặt.

Thay vì chỉ lưu **1 embedding**, hệ thống sẽ lưu **5 embeddings tương ứng với 5 góc mặt khác nhau**.

Điều này giúp hệ thống:

- nhận diện tốt hơn khi khuôn mặt **không nhìn thẳng vào camera**
- giảm lỗi **false negative**
- tăng độ ổn định trong môi trường thực tế

---

# 2. Các góc mặt cần thu thập

Trong quá trình đăng ký, hệ thống sẽ yêu cầu người dùng thực hiện **5 góc mặt khác nhau**.

| Pose    | Mô tả                  |
| ------- | ---------------------- |
| Frontal | Nhìn thẳng vào camera  |
| Down    | Hơi cúi mặt xuống      |
| Up      | Hơi ngước mặt lên      |
| Left    | Quay mặt nhẹ sang trái |
| Right   | Quay mặt nhẹ sang phải |

UI nên hiển thị hướng dẫn như sau:

```
Step 1: Look straight
Step 2: Look slightly down
Step 3: Look slightly up
Step 4: Turn head slightly left
Step 5: Turn head slightly right
```

---

# 3. Pipeline xử lý cho mỗi frame

Mỗi góc mặt sẽ đi qua pipeline xử lý giống nhau.

```
Camera Frame
    ↓
Face Detection (SCRFD)
    ↓
Face Selection (largest face)
    ↓
Face Alignment (112x112)
    ↓
Liveness Check
    ↓
Face Embedding
    ↓
Normalize Embedding
    ↓
Save Vector
```

---

# 4. Quy trình Enrollment

## Step 1 – Khởi tạo Enrollment

Khi bắt đầu đăng ký nhân viên:

```
employee_id
employee_name
```

Khởi tạo danh sách embedding:

```
embeddings = []
```

---

## Step 2 – Capture từng pose

Lặp qua danh sách pose:

```
poses = ["frontal", "down", "up", "left", "right"]
```

Đối với mỗi pose:

1. Hiển thị hướng dẫn cho người dùng
2. Capture frame từ camera
3. Detect face
4. Align face
5. Liveness check
6. Extract embedding
7. Normalize vector
8. Lưu embedding

---

# 5. Face Selection

Nếu detector trả nhiều khuôn mặt:

```
faces = detector.detect(frame)
```

Chỉ chọn **khuôn mặt lớn nhất**:

```
largest_face = max(faces, key=lambda f: area(f.bbox))
```

Điều này đảm bảo hệ thống sử dụng đúng khuôn mặt của người đang đăng ký.

---

# 6. Face Alignment

Face phải được align về kích thước chuẩn:

```
112 x 112
```

Alignment sử dụng **5 landmark points**:

```
left_eye
right_eye
nose
left_mouth
right_mouth
```

Function:

```
aligned_face = aligner.align(frame, landmarks)
```

---

# 7. Liveness Check

Trước khi tạo embedding, cần kiểm tra **người thật**.

```
is_live = liveness.check(aligned_face)
```

Nếu không pass:

```
reject frame
capture lại
```

---

# 8. Tạo Embedding

Embedding được tạo bằng model:

```
MobileFaceNet
hoặc
ArcFace
```

```
embedding = embedder.get_embedding(aligned_face)
```

Vector output:

```
dimension = 512
```

---

# 9. Normalize Embedding

Embedding **bắt buộc phải normalize** trước khi lưu.

```
embedding = embedding / ||embedding||
```

Ví dụ:

```python
embedding = embedding / np.linalg.norm(embedding)
```

Sau normalize:

```
vector_norm ≈ 1.0
```

---

# 10. Lưu nhiều embedding cho một user

Sau khi hoàn thành 5 pose:

```
embeddings = [
    embedding_frontal,
    embedding_down,
    embedding_up,
    embedding_left,
    embedding_right
]
```

Mỗi embedding sẽ được lưu vào FAISS.

---

# 11. Lưu vào Vector Database

Ví dụ sử dụng FAISS:

```
faiss_index.add(embedding)
```

Đồng thời lưu mapping:

| vector_id | employee_id | pose    |
| --------- | ----------- | ------- |
| 0         | emp01       | frontal |
| 1         | emp01       | down    |
| 2         | emp01       | up      |
| 3         | emp01       | left    |
| 4         | emp01       | right   |

Metadata này có thể lưu trong:

```
SQLite
```

---

# 12. Recognition Flow

Khi check-in:

```
query_embedding
↓
FAISS search
↓
top_k results
```

Ví dụ:

```
D, I = index.search(query_embedding, k=5)
```

Sau đó mapping:

```
vector_id → employee_id
```

Chọn kết quả có **similarity cao nhất**.

---

# 13. Threshold nhận diện

Ngưỡng khuyến nghị:

```
cosine similarity ≥ 0.45
```

Có thể tinh chỉnh tùy dataset thực tế.

---

# 14. Các frame cần loại bỏ

Không nên tạo embedding từ các frame chất lượng thấp.

Filter:

| Condition         | Action |
| ----------------- | ------ |
| blur image        | reject |
| face quá nhỏ      | reject |
| detect score thấp | reject |
| liveness fail     | reject |

---

# 15. Best Practices

Để tăng độ chính xác hệ thống:

```
[✓] lưu nhiều embedding cho mỗi user
[✓] normalize vector
[✓] align face đúng chuẩn
[✓] chọn face lớn nhất
[✓] filter frame chất lượng thấp
```

Không nên:

```
[✗] chỉ lưu 1 embedding
[✗] không normalize vector
[✗] embed face chưa align
```

---

# 16. Ví dụ Flow Enrollment

```
Start Enrollment
    ↓
Capture Frontal
    ↓
Capture Down
    ↓
Capture Up
    ↓
Capture Left
    ↓
Capture Right
    ↓
Save 5 embeddings
    ↓
Enrollment Complete
```

---

# 17. Tổng kết

Multi-pose enrollment giúp hệ thống:

- tăng độ chính xác nhận diện
- giảm lỗi khi khuôn mặt không nhìn thẳng
- hoạt động ổn định hơn trong môi trường thực tế

Mô hình lưu trữ:

```
1 Employee
    ↓
5 Embeddings
```

Kiến trúc hệ thống:

```
Camera
 ↓
Face Detection
 ↓
Face Alignment
 ↓
Liveness
 ↓
Embedding
 ↓
VectorDB (FAISS)
```

Phương pháp này phù hợp với hệ thống **face check-in chạy trên Raspberry Pi** với số lượng nhân viên vừa phải.

# Face Guide System

**Internal Check-in System – Camera Positioning Guide**

---

# 1. Mục tiêu

Module **Face Guide** giúp người dùng đặt khuôn mặt đúng vị trí trước camera để đảm bảo:

- khuôn mặt **không quá gần**
- khuôn mặt **không quá xa**
- khuôn mặt **ở trung tâm frame**

Khi khuôn mặt nằm **vừa trong khung guide**, hệ thống mới bắt đầu pipeline:

```
Detect → Align → Liveness → Embedding → Recognition
```

Điều này giúp:

- tăng chất lượng embedding
- giảm lỗi detect sai
- đảm bảo hệ thống hoạt động ổn định với **mọi loại camera**

---

# 2. Nguyên tắc thiết kế

Camera của mỗi thiết bị có thể khác nhau:

- độ phân giải khác nhau
- góc nhìn (FOV) khác nhau
- kích thước frame khác nhau

Vì vậy **Face Guide không dùng pixel cố định** mà sử dụng **tỉ lệ phần trăm của frame camera**.

Guide box sẽ được tính theo:

```
guide_box_size = min(frame_width, frame_height) × ratio
```

Trong đó:

```
ratio ≈ 0.40
```

Tức là khung guide chiếm khoảng **40% kích thước frame**.

Điều này giúp hệ thống hoạt động ổn định với mọi camera.

---

# 3. Vị trí của Guide Box

Guide box luôn nằm **ở trung tâm frame camera**.

```
center_x = frame_width / 2
center_y = frame_height / 2
```

Bounding box của guide:

```
x1 = center_x - guide_size / 2
y1 = center_y - guide_size / 2
x2 = center_x + guide_size / 2
y2 = center_y + guide_size / 2
```

---

# 4. Ví dụ kích thước Guide Box

| Camera Resolution | Guide Box (~40%) |
| ----------------- | ---------------- |
| 640 × 480         | ~190 px          |
| 1280 × 720        | ~280 px          |
| 1920 × 1080       | ~430 px          |

Nhờ vậy guide box luôn **tỉ lệ hợp lý với frame camera**.

---

# 5. Điều kiện để chấp nhận khuôn mặt

Sau khi detect face:

```
faces = detector.detect(frame)
```

Chọn **khuôn mặt lớn nhất**.

```
face = select_largest_face(faces)
```

Sau đó kiểm tra 2 điều kiện:

---

# 5.1 Kiểm tra kích thước khuôn mặt

Chiều cao hoặc chiều rộng của face:

```
face_size = max(face_width, face_height)
```

Điều kiện hợp lệ:

```
0.7 × guide_size  < face_size <  1.2 × guide_size
```

Nếu:

| Condition    | Feedback    |
| ------------ | ----------- |
| face quá nhỏ | Move closer |
| face quá lớn | Move back   |

---

# 5.2 Kiểm tra vị trí khuôn mặt

Tâm khuôn mặt:

```
face_center_x
face_center_y
```

Khoảng cách tới tâm frame:

```
dx = abs(face_center_x - frame_center_x)
dy = abs(face_center_y - frame_center_y)
```

Điều kiện hợp lệ:

```
dx < guide_size × 0.3
dy < guide_size × 0.3
```

Nếu không đạt:

```
Center your face
```

---

# 6. Khi nào pipeline AI được kích hoạt

Pipeline chỉ chạy khi **face hợp lệ trong guide box**.

```
if face_valid:
    run_pipeline()
else:
    show_feedback()
```

Pipeline AI:

```
Face Detection
    ↓
Face Alignment
    ↓
Liveness Check
    ↓
Face Embedding
    ↓
Recognition
```

Điều này giúp giảm:

- xử lý frame không cần thiết
- detect sai
- embedding chất lượng thấp

---

# 7. Áp dụng cho Enrollment

Face Guide cũng được sử dụng trong quá trình **đăng ký nhân viên**.

Quy trình:

```
Step 1: Look straight
Step 2: Look slightly down
Step 3: Look slightly up
Step 4: Turn head left
Step 5: Turn head right
```

Mỗi pose sẽ được capture khi **face nằm trong guide box**.

---

# 8. Pipeline Enrollment

```
Camera Frame
    ↓
Face Guide Check
    ↓
Face Detection
    ↓
Face Alignment
    ↓
Liveness Check
    ↓
Face Embedding
    ↓
Normalize Vector
    ↓
Save Vector
```

Mỗi pose tạo **1 embedding**.

Sau 5 pose:

```
employee_id
    ├── embedding_1 (frontal)
    ├── embedding_2 (down)
    ├── embedding_3 (up)
    ├── embedding_4 (left)
    └── embedding_5 (right)
```

Các embedding được lưu vào **FAISS vector database**.

---

# 9. Recognition Flow

Trong quá trình check-in:

```
query_embedding
↓
FAISS search (top_k)
↓
mapping vector_id → employee_id
↓
return best match
```

Nhờ lưu nhiều embedding, hệ thống nhận diện tốt hơn khi:

- khuôn mặt hơi nghiêng
- người dùng không nhìn thẳng camera

---

# 10. UI Feedback cho người dùng

Guide box nên hiển thị **feedback trực tiếp**.

| Condition         | Message          |
| ----------------- | ---------------- |
| Face too small    | Move closer      |
| Face too large    | Move back        |
| Face not centered | Center your face |
| Face OK           | Hold still       |

Có thể đổi màu guide box:

| Status    | Color  |
| --------- | ------ |
| invalid   | red    |
| adjusting | yellow |
| valid     | green  |

---

# 11. Ví dụ pseudo code

```
frame = camera.read()

draw_guide_box(frame)

faces = detector.detect(frame)

if faces:

    face = select_largest(faces)

    if guide.is_valid(face):

        aligned = aligner.align(frame, face.landmark)

        embedding = embedder.get_embedding(aligned)

        result = matcher.search(embedding)

        show_result(result)

    else:

        show_feedback()

else:

    show_message("No face detected")
```

---

# 12. Ưu điểm của Face Guide

Face Guide giúp hệ thống:

- hoạt động ổn định với nhiều loại camera
- đảm bảo face size hợp lý
- tăng độ chính xác của embedding
- cải thiện trải nghiệm người dùng

Vì vậy **Face Guide là thành phần bắt buộc trong hệ thống check-in bằng khuôn mặt**.

---

# 13. Tóm tắt

Face Guide được thiết kế dựa trên **tỉ lệ phần trăm của frame camera**.

```
guide_size ≈ 40% frame
```

Pipeline hoạt động khi:

```
face size hợp lệ
+
face nằm trong center frame
```

Enrollment:

```
capture 5 poses
save 5 embeddings
```

Recognition:

```
search embedding trong FAISS
```

Giải pháp này giúp hệ thống hoạt động ổn định trên:

- laptop camera
- USB camera
- Raspberry Pi camera
- kiosk camera

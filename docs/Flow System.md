# FLOW 1 --- ĐĂNG KÝ USER (Enrollment Pipeline)

Mục tiêu: tạo embedding chất lượng cao và lưu vào VectorDB.

## Pipeline chính thức

```
Camera → Face Detect → Quality Filter → Liveness → Alignment → Embedding → Store VectorDB
```

## Step-by-step chuẩn triển khai

1️⃣ Capture nhiều frame (không chỉ 1 ảnh)

- Lấy 5--10 frame

- Chọn frame tốt nhất theo quality score

2️⃣ Detect khuôn mặt

- SCRFD

- Chỉ lấy face lớn nhất

3️⃣ Quality filter (rất quan trọng)

- blur detection

- face size threshold

- góc mặt hợp lệ\
  → nếu fail → yêu cầu chụp lại

4️⃣ Passive Liveness

- MiniFASNet

- Nếu fail → reject đăng ký

5️⃣ Face alignment

- affine transform theo landmark

- normalize input cho model recognition

6️⃣ Embedding extraction

- MobileFaceNet

- Normalize vector

7️⃣ Lưu vào VectorDB

- Lưu:
  - employee_id

  - embedding vector

  - metadata (time, device)

👉 Khuyến nghị production:

- Lưu trung bình embedding từ nhiều frame

- Điều này tăng accuracy rất rõ

---

# FLOW 2 --- CHECKIN (Recognition Pipeline)

Mục tiêu: nhận diện realtime với latency thấp.

## Pipeline chính thức

```
Camera → Detect → Track → Anti-Spam → Liveness → Embedding → Matching → Checkin Event
```

## Step-by-step chuẩn triển khai

1️⃣ Camera stream liên tục

2️⃣ Detect + Tracker ID

- gán ID theo IoU

- nếu ID đã checkin < 60s → skip AI (tiết kiệm CPU)

3️⃣ Crop từ frame gốc 1080p

4️⃣ Passive Liveness

5️⃣ Embedding extraction

6️⃣ Matching với VectorDB

- cosine similarity

- threshold decision

7️⃣ Trigger checkin

- gửi API

- log local

- update UI

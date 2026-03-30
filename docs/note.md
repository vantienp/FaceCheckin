1. # Lưu ý số 1 -- SCRFD Decoder (rất dễ sai)

Bạn viết:

```
SCRFD (strides 8, 16, 32)
```

Cần đặc biệt chú ý:

### SCRFD output rất phức tạp

Model trả:

```
cls score
bbox
kps
```

cho mỗi stride.

Ví dụ:

```
stride 8
stride 16
stride 32
```

Nếu decode sai:

```
bbox sai
landmark sai
```

→ alignment sai
→ embedding sai
→ FAISS match sai

Đây là **nguyên nhân phổ biến khiến mọi người bị lỗi "ai cũng giống nhau"**.

### Recommendation

Ngay khi xong detector:

test với script:

```
python test_detector.py
```

hiển thị:

```
bbox
5 landmarks
confidence
```

và **overlay lên ảnh**.

Checklist:

```
[ ] bbox đúng vị trí
[ ] landmark đúng mắt/mũi/miệng
[ ] landmark không bị lệch
```

Nếu landmark sai → **alignment sẽ fail hoàn toàn**.

Tham khảo và sử dụng mã nguồn của InsightFace với @./app/insightface_utils/scrfd.py

Trong đó có:

```
decode_bbox()
decode_landmark()
distance2bbox()
distance2kps()
```

### Nếu copy logic này

Bạn tránh được:

```
bbox sai vị trí
landmark sai
detect nhiều bbox lạ
```

Đây chính là lỗi bạn từng gặp:

> detect nhiều bbox nhỏ quanh mắt

### Landmark order sai

ArcFace alignment yêu cầu landmark đúng thứ tự:

```
left_eye
right_eye
nose
left_mouth
right_mouth
```

Nếu thứ tự sai:

```
alignment sai
embedding sai hoàn toàn
```

InsightFace đảm bảo output của SCRFD:

```
kps[0] = left eye
kps[1] = right eye
kps[2] = nose
kps[3] = left mouth
kps[4] = right mouth
```

Nếu dùng decoder của repo → **không bị sai thứ tự**.

---

# 2. Lưu ý số 2 -- Alignment phải chuẩn ArcFace

Bạn viết:

```
112x112 cho MobileFaceNet
```

Chuẩn.

Nhưng cần đảm bảo dùng **ArcFace template**.

Template chuẩn:

```
[[38.2946, 51.6963],
 [73.5318, 51.5014],
 [56.0252, 71.7366],
 [41.5493, 92.3655],
 [70.7299, 92.2041]]
```

Sai template → embedding drift.

Checklist:

```
[ ] 5 landmark order đúng
[ ] similarity transform đúng
[ ] output face 112x112
```

Test đơn giản:

Hiển thị face sau align:

```
aligned_face.jpg
```

Nếu:

```
mắt ngang
mũi giữa
```

→ đúng.

### Alignment sai template

Alignment là **nguồn bug số 2 sau detector**.

InsightFace có implementation chuẩn trong:

@./app/insightface_utils/face_align.py

Function quan trọng:

```
norm_crop()
estimate_norm()
```

Template ArcFace chuẩn:

```
112x112
5 landmarks
```

Nếu bạn dùng code từ repo → tránh lỗi:

```
face bị nghiêng
mắt không ngang
embedding không ổn định
```

### Similarity transform sai

Đây là lỗi nhiều dev tự viết.

InsightFace dùng:

```
similarity transform
affine transform
```

File:

@./app/insightface_utils/transform.py

Nếu dùng lại code này → tránh bug:

```
warp sai
scale sai
rotation sai
```

---

# 3. Lưu ý số 3 -- Normalize embedding (bug cực kỳ phổ biến)

Embedding model (ArcFace / MobileFaceNet) trả vector:

```
512D
```

Nhưng nếu **không normalize**:

FAISS cosine search sẽ sai.

Phải luôn:

```python
embedding = embedding / np.linalg.norm(embedding)
```

Checklist:

```
print(np.linalg.norm(embedding))
```

kết quả phải:

```
~1.0
```

### Embedding preprocessing sai

ArcFace / MobileFaceNet yêu cầu preprocessing chuẩn:

```
BGR → RGB
normalize
transpose
```

InsightFace wrapper đã xử lý đúng.

File:

```
model_zoo/arcface_onnx.py
```

Nếu copy logic preprocessing → tránh bug:

```
embedding vector sai distribution
cosine similarity vô nghĩa
---

# 4. Lưu ý số 4 -- FAISS index type

Đối với Raspberry + small dataset (ví dụ < 10k employee):

khuyến nghị:

```

IndexFlatIP

```

không cần:

```

IVF
PQ
HNSW

````

Cấu hình:

```python
faiss.IndexFlatIP(512)
````

vì:

```
cosine similarity = inner product khi vector normalized
```

---

# 5. Lưu ý số 5 -- Enrollment logic (rất quan trọng)

Bạn viết:

```
lấy nhiều frame, chọn frame tốt nhất
```

Đây là **best practice**.

Nhưng cần define rõ tiêu chí:

### nên filter theo:

```
face size
pose
blur
liveness
```

Ví dụ:

chọn frame có:

```
largest bbox
highest score
```

hoặc

lấy **5 embedding rồi average**:

```
embedding_final = mean(embeddings)
normalize
```

Cách này giúp:

```
robust recognition
```

---

# 6. Lưu ý số 6 -- Camera pipeline (CPU bottleneck)

Trên Raspberry Pi:

camera pipeline thường là **bottleneck số 1**.

FrameBuffer bạn đề xuất là đúng.

Nhưng nên design:

```
Camera Thread
 ↓
FrameBuffer (queue)
 ↓
Pipeline Thread
```

Ví dụ:

```
capture thread
processing thread
```

tránh:

```
capture → detect → capture → detect
```

---

# 7. Lưu ý số 7 -- Liveness model

Bạn dự định dùng:

```
MiniFASNetV2
```

Đây là model tốt nhưng cần kiểm tra:

```
input size
latency
```

Trên Raspberry có thể:

```
~20-30ms
```

Nếu chậm:

có thể:

```
run liveness every N frames
```

ví dụ:

```
1 lần / 5 frames
```

---

# 8. Một cải tiến nhỏ cho kiến trúc

Bạn có:

```
ai/
    liveness
    embedder
```

Mình khuyên thêm module:

```
vision/
    face_selector.py
```

nhiệm vụ:

```
chọn face lớn nhất
```

tránh bug:

```
detect nhiều bbox nhỏ
```

logic:

```
faces = detector.detect()

face = select_largest(faces)
```

---

# 9. Metrics nên log ngay từ đầu

Trong logger:

log:

```
detect_time
align_time
embedding_time
faiss_time
total_latency
```

Ví dụ:

```
Frame latency: 85ms
```

Sau này optimize dễ hơn.

---

# 10. KPI thực tế nên nhắm tới (Pi 5)

Mục tiêu hợp lý:

```
detect: ~20ms
align: ~2ms
embedding: ~10ms
faiss: ~1ms
```

Total:

```
< 50ms / frame
```

~20 FPS.

---

# 11. Một lỗi cực kỳ phổ biến cần tránh

Không bao giờ:

```
load ONNX model mỗi request
```

Sai:

```
detect()
    load_model()
```

Đúng:

```
init()
    load_model()

runtime
    detect()
```

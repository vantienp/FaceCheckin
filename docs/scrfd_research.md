# 🎯 SCRFD_500M_BNKPS --- OUTPUT THỰC SỰ LÀ GÌ?

SCRFD là detector anchor-based, output theo **multi-scale feature maps**.

Model `scrfd_500m_bnkps.onnx` thường trả về:

### Output tensors (theo stride)

| Output   | Ý nghĩa                   |
| -------- | ------------------------- |
| score_8  | confidence stride 8       |
| bbox_8   | bbox regression stride 8  |
| kps_8    | 5 landmarks stride 8      |
| score_16 | confidence stride 16      |
| bbox_16  | bbox regression stride 16 |
| kps_16   | 5 landmarks stride 16     |
| score_32 | confidence stride 32      |
| bbox_32  | bbox regression stride 32 |
| kps_32   | 5 landmarks stride 32     |

👉 3 scale = detect mặt nhỏ, vừa, lớn.

---

# 🧠 CÁCH HIỂU OUTPUT SHAPE

Giả sử input model: **640×640**

### Với stride = 8

Feature map size:

640 / 8 = 80\
→ 80 × 80 grid cells

Mỗi cell:

- 1 score

- 4 bbox offset

- 10 landmark offset (5 điểm × 2)

Tổng detection candidates:

```code
80 × 80 = 6400 candidates
```

Tương tự:

- stride 16 → 40×40 = 1600

- stride 32 → 20×20 = 400

👉 Tổng ~8400 candidates mỗi frame

Decoder của bạn sẽ lọc từ đây.

---

# 📦 Ý NGHĨA TỪNG OUTPUT

## 1️⃣ score tensor

```python
score_map[h, w]
```

- xác suất có face

- chưa threshold

- cần sigmoid nếu model chưa áp

---

## 2️⃣ bbox regression

```python
dx1, dy1, dx2, dy2
```

Đây KHÔNG phải bbox trực tiếp.\
Nó là offset từ anchor center.

Công thức decode chuẩn:

```code
x_center = (col + 0.5) * stride
y_center = (row + 0.5) * stride

x1 = x_center - dx1 * stride
y1 = y_center - dy1 * stride
x2 = x_center + dx2 * stride
y2 = y_center + dy2 * stride
```

3️⃣ landmark regression (bnkps)

5 điểm chuẩn:

Index Ý nghĩa
0 mắt trái
1 mắt phải
2 mũi
3 miệng trái
4 miệng phải

Decode giống bbox:

```code
kx = x_center + offset_x * stride
ky = y_center + offset_y * stride
```

---

# 🧮 DECODER PIPELINE CHUẨN

Đây là logic bạn cần implement.

## Step 1 --- iterate qua từng stride

```python
for stride in [8, 16, 32]:
```

---

## Step 2 --- threshold score

```python
mask = score > conf_threshold
```

Chỉ decode các cell có score cao.

---

## Step 3 --- decode bbox + landmark

Tính center từ grid index\
Áp offset\
Sinh bbox pixel coordinates

---

## Step 4 --- gom tất cả candidate từ 3 scale

```python
all_boxes.append(...)
all_scores.append(...)
all_landmarks.append(...)
```

---

## Step 5 --- Non-Maximum Suppression

SCRFD không tự NMS trong ONNX.

```python
keep = nms(boxes, scores, iou_threshold)
```

👉 bước này bắt buộc.

---

# 🖼️ SCALE VỀ KÍCH THƯỚC FRAME GỐC

Rất quan trọng --- đây chính là phần bạn nhắc trong yêu cầu.

Model input ≠ frame gốc.

Nếu bạn resize frame từ:

```code
original: 1280×720
input: 640×640 (letterbox)
```

Phải reverse transform:

### Nếu resize không giữ aspect ratio

```code
scale_x = original_w / input_w
scale_y = original_h / input_h

x *= scale_x
y *= scale_y
```

---

### Nếu letterbox (khuyến nghị)

Phải remove padding trước khi scale.

```code
x = (x - pad_x) / scale
y = (y - pad_y) / scale
```

👉 Nếu không làm đúng → bbox lệch vị trí thật.

---

# 🚫 "LOẠI BỎ HEURISTIC THÔ" NGHĨA LÀ GÌ?

Trong demo repo SCRFD thường có:

❌ hard-coded min face size\
❌ chỉ lấy bbox lớn nhất\
❌ threshold cố định trong code\
❌ scale magic number\
❌ filter theo aspect ratio

Production nên:

✔ threshold trong config\
✔ không giả định kích thước mặt\
✔ không sửa bbox bằng tay\
✔ decoder thuần toán học

---

# ✅ OUTPUT CHUẨN MODULE CỦA BẠN PHẢI TRẢ VỀ

```python
FaceBox(
    bbox=(x1, y1, x2, y2),
    landmark=np.array([[x,y]...]),
    score=float
)
```

Tọa độ phải:

- pixel space ảnh gốc

- không normalized

---

# ⚠️ LỖI PHỔ BIẾN TEAM DEV HAY MẮC

1️⃣ Quên normalize input → detect sai\
2️⃣ Decode bbox sai hướng offset\
3️⃣ Không scale về frame gốc\
4️⃣ NMS trước khi merge multi-scale\
5️⃣ Landmark lệch vì không remove padding

---

# 🧭 Định nghĩa task kỹ thuật đúng cho dev

Công việc thực sự là:

✔ đọc shape output ONNX runtime\
✔ implement anchor grid generator\
✔ decode bbox + kps\
✔ implement NMS\
✔ reverse resize transform\
✔ viết unit test với ảnh known-face

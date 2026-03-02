# 🔎 VẤN ĐỀ 1

Detector tạo nhiều bbox nhỏ quanh mắt dù conf trong setting là 0.85

```python
"recognition": {"similarity_threshold": 0.85}
```

Mô tả: ngoài mặt của nhân viên đang register/check-in được đánh bbox khá to ra thì còn nhiều bbox nhỏ khác xung quanh cũng được đánh, đôi khi là một bbox nhỏ được đánh vào vị trí mắt của nhân viên đang thực hiện checkin.

## Detector trả nhiều bbox nhỏ bất thường (kể cả vùng mắt)

### Nguyên nhân khả dĩ (ưu tiên kiểm tra từ trên xuống)

### 1️⃣ Decode bbox sai công thức

- Không nhân offset với stride khi decode

- Sai công thức chuyển từ grid → pixel

- Decode landmark sai hệ tọa độ

- Không scale bbox về kích thước frame gốc

👉 Triệu chứng:

- bbox nhỏ quanh mắt hoặc vùng không phải mặt

- bbox lệch so với khuôn mặt thật

---

### 2️⃣ Resize / letterbox bị xử lý sai

- Không remove padding trước khi scale bbox

- Scale theo width/height sai tỉ lệ

- Dùng resize không giữ aspect ratio nhưng scale như letterbox

👉 Triệu chứng:

- bbox vị trí đúng nhưng kích thước sai

- landmark không nằm trên khuôn mặt

---

### 3️⃣ Non-Maximum Suppression (NMS) không hoạt động đúng

- Không áp dụng NMS sau khi gom multi-scale

- IoU tính sai

- threshold IoU không hợp lý

- shape input NMS sai

👉 Triệu chứng:

- nhiều bbox chồng lên nhau

- bbox lớn + bbox nhỏ cùng tồn tại

---

### 4️⃣ Preprocessing input sai chuẩn model

- Ảnh chưa convert BGR → RGB

- Chưa normalize đúng scale

- Sai dtype (uint8 thay vì float32)

- Sai layout HWC/CHW

👉 Triệu chứng:

- confidence cao nhưng bbox sai vị trí

---

### 5️⃣ Threshold áp dụng sai vị trí pipeline

- threshold trước khi decode thay vì sau

- dùng score chưa qua sigmoid

- threshold cấu hình nhưng không được sử dụng thực tế

👉 Triệu chứng:

- tăng threshold nhưng số bbox không giảm

---

# 🔎 VẤN ĐỀ 2

## Ai cũng match cùng một nhân viên với similarity rất cao

Mô tả: kết quả khi đăng ký và check in thì có vẻ như đang gặp vấn đề khi mà các nhân viên khác nhau checkin thì kết quả luôn trả về thành công với số điểm score>=0.9 với id được checkin là id của nhân viên đầu tiên được đăng ký, kể cả nhân viên chưa đăng ký khi checkin cũng được checkin thành công với số điểm tương đương?

Đây là lỗi nghiêm trọng → gần như chắc chắn nằm ở embedding hoặc FAISS.

### 1️⃣ Embedding bị lỗi hoặc không thay đổi theo ảnh

- model không chạy đúng

- input vào model luôn giống nhau

- ảnh align bị sai hoặc bị đen

- vector output gần như hằng số

- embedding dimension sai

👉 Cách nhận biết:

- norm vector ≈ 0 hoặc giống nhau giữa nhiều người

- similarity giữa người khác nhau vẫn rất cao

---

### 2️⃣ Alignment sai → model nhận ảnh không hợp lệ

- affine transform sai

- landmark sai thứ tự

- warp ảnh sai vùng

- output không phải khuôn mặt

👉 Cách nhận biết:

- lưu ảnh aligned ra file → không phải mặt người

---

### 3️⃣ Normalize embedding sai trước khi lưu/search

- không normalize vector

- normalize sai shape

- normalize nhiều lần sai công thức

- vector zero → cosine similarity ảo

👉 Cách nhận biết:

- norm vector ≠ 1

- similarity luôn cao bất thường

---

### 4️⃣ FAISS index hoặc mapping id bị lỗi

- id_map không khớp với số vector

- index load/save sai

- luôn trả vector đầu tiên

- index bị overwrite khi add

👉 Cách nhận biết:

- index.ntotal ≠ len(id_map)

- search luôn trả cùng id

---

### 5️⃣ Logic threshold match sai

- threshold quá thấp

- score không được so sánh đúng chiều

- trả match dù score < threshold

- không kiểm tra None result

👉 Cách nhận biết:

- người chưa đăng ký vẫn match thành công

---

### 6️⃣ Crop sai khuôn mặt trước khi embed

- crop từ bbox sai scale

- crop từ frame resize thay vì frame gốc

- crop sai thứ tự x/y

- landmark không cùng hệ tọa độ với frame

👉 Triệu chứng:

- embedding không phân biệt người

---

# 🧪 CHECKLIST DEBUG NHANH

### Detector

- Lưu ảnh với bbox + landmark sau decode

- In bbox pixel coords

- Kiểm tra bbox nằm đúng vị trí mặt

### Alignment

- Lưu ảnh aligned 112×112 ra file

- Xác nhận ảnh là mặt thẳng, không méo

### Embedding

- In shape embedding

- In norm vector (phải gần 1)

- So similarity giữa 2 người khác nhau

### FAISS

- In số vector trong index

- In id_map

- Test search với vector known

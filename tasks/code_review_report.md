### 1. Tổng quan Kiến trúc (Architecture)

Hệ thống được thiết kế theo mô hình Layered Architecture (Kiến trúc phân lớp) rất rõ   

ràng, giúp tách biệt trách nhiệm (Separation of Concerns):

- API Layer (`app/api/`): Sử dụng FastAPI, định nghĩa các endpoint và schema (Pydantic).

- Service Layer (`app/services/`): Chứa logic nghiệp vụ chính (CheckinService, EnrollmentService, AntiSpamService).

- Pipeline Layer (`app/pipeline/`): Điều phối luồng xử lý AI (Detection -> Alignment -> Liveness -> Embedding).

- Vision/AI Layer (`app/vision/, app/ai/`): Các wrapper cho mô hình ONNX (SCRFD, ArcFace, MiniFASNet).

- Recognition Layer (`app/recognition/`): Quản lý Vector DB (Faiss) và logic so khớp    (Matcher).

- Storage Layer (`app/storage/`): Quản lý dữ liệu quan hệ (SQLite) và các Repository.

---

### 2. Các vấn đề nghiêm trọng (Critical & High Issues)

```
┌──────────┬──────────┬────────────────────────────────────────────────────────────┐
│ Mức độ   │ Vấn đề   │ Chi tiết                                                   │
├──────────┼──────────┼────────────────────────────────────────────────────────────┤
│ CRITICAL │ Thiếu    │ Mặc dù verify_api_key đã được định nghĩa trong deps.py,    │
│          │ xác thực │ nhưng nó chưa được áp dụng vào các route trong admin.py,   │
│          │ API Key  │ checkin.py, v.v. Hệ thống hiện đang mở hoàn toàn.          │
│ HIGH     │ Hiệu     │ Trong EnrollmentService.enroll, mỗi khi thêm một ảnh (5    │
│          │ năng Ghi │ ảnh/lần), matcher.add_employee gọi db.save() để ghi toàn   │
│          │ đĩa      │ bộ index (~512D x N) xuống đĩa. Việc này lặp lại 5 lần cho │
│          │ FAISS    │ một yêu cầu đăng ký, gây lãng phí IO cực lớn.              │
│ MEDIUM   │ Logic    │ FaissDB.delete sử dụng reconstruct để xây dựng lại index   │
│          │ Xóa Nhân │ từ đầu. Cách này hoạt động với quy mô nhỏ nhưng có thể lỗi │
│          │ viên     │ nếu index không hỗ trợ reconstruct hoặc trở nên rất chậm   │
│          │          │ khi số lượng nhân viên tăng lên.                           │
│ MEDIUM   │ Ràng     │ checkin_logs có khóa ngoại đến employees, nhưng khi không  │
│          │ buộc     │ nhận diện được, hệ thống lưu employee_id="UNKNOWN". Hiện   │
│          │ Khóa     │ tại SQLite chưa bật foreign_keys = ON nên chưa lỗi, nhưng  │
│          │ ngoại    │ đây là thiết kế chưa chặt chẽ.                             │
└──────────┴──────────┴────────────────────────────────────────────────────────────┘
```

---

### 3. Nợ kỹ thuật & Điểm cần cải thiện (Technical Debt)

1. Xử lý Bất đồng bộ (Concurrency): Có sự không nhất quán khi sử dụng `run_in_threadpool` (trong `checkin.py`) và `asyncio.to_thread` (trong `admin.py`). Dù cả hai đều dùng thread pool nhưng nên thống nhất một cách tiếp cận.

2. Logic Upsert: Trong EnrollmentService, logic kiểm tra nhân viên tồn tại rồi mới cập nhật/thêm mới đang được viết ở tầng Service. Nên chuyển thành phương thức upsert trong EmployeeRepository.

3. Hàm lỗi thời (Deprecated): AntiSpamService sử dụng `datetime.utcnow()`, hàm này đã bị đánh dấu lỗi thời từ Python 3.12. Nên chuyển sang `datetime.now(timezone.utc)`.

4. Magic Numbers: Nhiều ngưỡng (threshold) và giá trị cấu hình vẫn đang hardcode trong code (ví dụ: 0.7 trong EnrollmentService) thay vì lấy hoàn toàn từ settings.

---

### 4. Đề xuất Hành động (Action Plan)

Để hoàn thiện hệ thống trước khi tích hợp IS, tôi đề xuất thực hiện các bước sau:

1. Bảo mật: Áp dụng Depends(verify_api_key) vào tất cả các Router hoặc Endpoint cần bảo vệ (đặc biệt là Admin và Enrollment).

2. Tối ưu FAISS: Chỉnh sửa Matcher để tách biệt thao tác add và save. Thêm phương thức bulk_add để chỉ save một lần duy nhất sau khi thêm tất cả embeddings của một nhân viên.

3. Chuẩn hóa Repository: Cải thiện EmployeeRepository với logic upsert và xử lý ngoại lệ (Exception) cụ thể hơn thay vì except Exception.

4. Tích hợp IS: Đảm bảo các CheckinResponse và EnrollmentResponse khớp với đặc tả API của hệ thống IS (như đã nêu trong `docs/IS_Integration_API.md`). -> Bản này đã cũ, bỏ qua phần 4 này.

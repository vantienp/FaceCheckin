# Kế hoạch Tái cấu trúc Hệ thống AI-BE (Internal Check-in)

**Mục tiêu:** Tách biệt hệ thống hiện tại thành một Backend Service (AI-BE) độc lập chỉ cung cấp các REST API. Hệ thống mới sẽ không chứa logic UI (HTML/Templates) và không trực tiếp quản lý Camera. AI-BE sẽ giao tiếp với Internal System (IS) Backend và Frontend của công ty thông qua API.

## 1. Cấu trúc thư mục đề xuất (Tương lai)

```text
app/
├── api/
│   ├── v1/
│   │   ├── endpoints/
│   │   │   ├── checkin.py
│   │   │   ├── enrollment.py
│   │   │   └── vision.py
│   │   └── api_router.py
│   ├── schemas.py       # Pydantic models cho Req/Res
│   └── deps.py          # Dependency Injection (DB, Services)
├── core/
│   ├── config.py        # Pydantic Settings quản lý env/config
│   ├── logger.py
│   ├── types.py
│   └── onnx_model.py
├── services/            # Chứa CheckinService, EnrollmentService
├── pipeline/            # FacePipeline không đổi
├── vision/              # Detector, Aligner
├── ai/                  # Liveness, Embedder
├── recognition/         # FaissDB, Matcher
├── storage/             # SQLite, Repositories
└── main.py              # Entry point FastAPI thuần túy
```

## 2. Kế hoạch triển khai (Implementation Plan)

### Task 1: Thiết lập Quản lý Cấu hình (Pydantic Settings)

- **Tập tin tạo mới:** `app/core/config.py`
- **Tập tin thay đổi:** `app/configs/setting.py` (cũ -> deprecated), `app/services/checkin_service.py`
- **Nội dung:** Thay thế các magic numbers (ngưỡng liveness 0.2, process interval 0.5s) đang rải rác thành các biến cấu hình quản lý bằng `pydantic_settings.BaseSettings`.

### Task 2: Định nghĩa Data Schemas (Pydantic)

- **Tập tin tạo mới:** `app/api/schemas.py`
- **Nội dung:** Tạo các Pydantic models chặt chẽ cho API Request (chứa image base64 hoặc multipart) và API Response (CheckinResponse, DetectionResponse).

### Task 3: Tách biệt UI/Camera khỏi `app/main.py`

- **Tập tin thay đổi:** `app/main.py`
- **Nội dung:**
  - Xóa bỏ `CameraService`, Jinja2Templates, và luồng `gen_frames`.
  - Khởi tạo FastAPI router chuẩn mực. (UI cũ có thể dời sang một folder `demo_ui/` riêng biệt để không ảnh hưởng AI-BE).

### Task 4: Xây dựng các API Endpoints cốt lõi

- **Tập tin tạo mới:** `app/api/v1/endpoints/checkin.py`, `app/api/v1/endpoints/enrollment.py`, `app/api/deps.py`
- **Nội dung:**
  - Tạo API `POST /api/v1/checkin/process`: Nhận ảnh từ FE gửi lên, đưa vào `CheckinService`, trả về JSON.
  - Thiết lập `Dependency Injection` (`app/api/deps.py`) để cung cấp các instance của `FacePipeline`, `FaissDB`, `SQLiteDB` cho các endpoint mà không cần dùng biến global như cũ.

### Task 5: Refactor Enrollment Flow (Loại bỏ State in-memory)

- **Tập tin thay đổi:** `app/services/enrollment_service.py`
- **Nội dung:** Hiện tại biến `_temp_enrollments` lưu trữ tạm 5 tư thế trên RAM của BE. Cần chuyển trạng thái này sang một Session Table trên SQLite hoặc Redis, hoặc yêu cầu FE gửi đồng thời 5 ảnh trong 1 API call duy nhất `POST /api/v1/enroll/batch`. Ưu tiên gửi batch để BE hoàn toàn stateless.

---

## 3. Phân tích Rủi ro và Biện pháp giảm thiểu (Risk Analysis & Mitigation)

### Rủi ro 1: Suy giảm hiệu năng khi mã hóa/giải mã ảnh (Image I/O Overhead)

- **Vấn đề:** Thay vì đọc ảnh trực tiếp từ memory như hiện tại, AI-BE sẽ phải nhận ảnh qua mạng (multipart/form-data hoặc Base64) rồi giải mã bằng `cv2.imdecode`. Điều này thêm độ trễ (latency).
- **Giảm thiểu:** Cấu hình IS Frontend nén ảnh (JPEG quality ~80) và scale nhỏ (max 1080p hoặc 720p) trước khi đẩy lên API.

=> Chấp nhận biện pháp giảm thiểu: Yêu cầu FE của IS nén chất lượng ảnh về khoảng 1080p trước khi đẩy lên API.

### Rủi ro 2: Khó khăn trong việc duy trì Face Guide (UI Feedback)

- **Vấn đề:** Logic `FaceGuide` và vẽ bounding box (`draw_face_guide`) đang chạy ở tốc độ khung hình (30 FPS) trên luồng camera cục bộ. Nếu chờ AI-BE phản hồi qua API để vẽ box, giao diện sẽ bị giật lag nặng nề.
- **Giảm thiểu:** Phải triển khai một mô hình AI siêu nhẹ (ví dụ Face Detection WASM hoặc MediaPipe) chạy trực tiếp trên Frontend (trình duyệt/Edge device) để xử lý phần "Face Guide" và vẽ khung theo thời gian thực. AI-BE chỉ xử lý luồng "Check-in" khi ảnh đã hợp lệ.

=> Biện pháp giảm thiểu: Phần face guide này sẽ yêu cầu FE xử lý khung với tỉ lệ 50% so với camera của thiết bị và yêu cầu user tự đặt khuôn mặt của mình nằm gọn vào trong khung đó. Bỏ qua việc cần model detect để hướng dẫn.

### Rủi ro 3: State Management trong Enrollment

- **Vấn đề:** Backend hiện tại giữ state của 5 bước chụp ảnh đăng ký trong RAM. Khi chuyển sang REST API (stateless) và deploy multi-instance, state này sẽ bị mất hoặc không đồng bộ.
- **Giảm thiểu:** Như đã nêu ở Task 5, API Enrollment nên chuyển sang mô hình "One-shot" (Nhận 1 mảng 5 ảnh cùng lúc) hoặc sử dụng một session database (Redis/SQLite) để lưu các embedding tạm thời.

=> Chấp nhận biện pháp giảm thiểu: Trước tiên sẽ sử dụng cách cho nhận 1 mảng 5 ảnh cùng lúc. Sau khi hoàn thiện refactor và có các đánh giá sẽ tiến hành thay đổi những giải pháp tốt hơn.

### Rủi ro 4: Phá vỡ tính toàn vẹn của code cũ trong lúc chuyển đổi

- **Vấn đề:** Các bài test hiện tại (`test_ai.py`, `test_pipeline.py`) có thể bị lỗi nếu thay đổi sâu vào cách khởi tạo.
- **Giảm thiểu:** Quá trình refactor sẽ bắt đầu từ lớp API (ngoài cùng) và Pydantic/Config, cố gắng không sửa đổi logic lõi của `FacePipeline` hoặc `ONNXModel` để đảm bảo model AI vẫn hoạt động như cũ. Bổ sung Unit Test cho các API Endpoint mới bằng `TestClient`.

=> Biện pháp giảm thiểu: Tập trung vào việc refactor code chuẩn và sạch, đảm bảo flow hoạt động tốt. Các bài test hiện tại (`test_ai.py`, `test_pipeline.py`) được sinh ra để test thì nó sẽ phải thay đổi các cách gọi các class/func... theo repo mới refactor để test các flow.

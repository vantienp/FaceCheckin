# Code Review Report - Internal Face Checkin System

## 1. Tổng quan hệ thống (System Overview)
Hệ thống là một ứng dụng điểm danh nội bộ sử dụng nhận diện khuôn mặt thời gian thực. Hệ thống tích hợp các bước: phát hiện khuôn mặt (Detection), căn chỉnh (Alignment), kiểm tra thực thể (Liveness Check), trích xuất đặc trưng (Embedding) và so khớp (Matching) với cơ sở dữ liệu vector.

## 2. Cấu trúc thư mục (Repository Organization)
Dự án được tổ chức theo mô hình phân lớp (Layered Architecture) kết hợp với mô hình đường ống (Pipeline):
- `app/`: Thư mục mã nguồn chính.
    - `ai/`: Các wrapper cho mô hình AI chuyên biệt (Liveness, Embedder).
    - `capture/`: Dịch vụ thu thập hình ảnh từ Camera.
    - `configs/`: Quản lý cấu hình (YAML, Python settings).
    - `core/`: Các thành phần dùng chung cốt lõi (Base ONNX class, Types, Logger).
    - `pipeline/`: Lớp điều phối (Orchestrator) các bước AI.
    - `recognition/`: Quản lý nhận diện (FAISS, Matcher).
    - `services/`: Logic nghiệp vụ (Check-in, Enrollment, Anti-spam).
    - `storage/`: Lớp truy cập dữ liệu (SQLite, Repositories).
    - `ui/`: Giao diện người dùng (Templates).
    - `utils/`: Các hàm tiện ích (Xử lý ảnh, Profiler).
    - `vision/`: Các module thị giác máy tính (Detector, Aligner, Face Guide).
- `data/`: Lưu trữ dữ liệu (DB, FAISS index, Logs).
- `models/`: Chứa các file mô hình ONNX.
- `tasks/`: Quản lý kế hoạch và báo cáo.

## 3. Luồng hoạt động (System Flow)
Luồng chính từ Camera đến kết quả điểm danh:
1.  **Capture**: `CameraService` đọc frame từ thiết bị.
2.  **Face Guide**: `FaceGuide` kiểm tra xem khuôn mặt có nằm trong vùng quy định và có tư thế phù hợp không.
3.  **Pipeline**:
    - `SCRFDDetector`: Phát hiện khuôn mặt.
    - `FaceAligner`: Căn chỉnh khuôn mặt về dạng chuẩn.
    - `LivenessCheck`: Kiểm tra chống giả mạo.
    - `FaceEmbedder`: Trích xuất vector đặc trưng 512-d.
4.  **Recognition**: `Matcher` so sánh vector với `FaissDB`.
5.  **Service**: `CheckinService` thực hiện:
    - Kiểm tra Anti-spam.
    - Lưu lịch sử vào `CheckinRepository`.
    - Trả về thông tin nhân viên từ `EmployeeRepository`.

## 4. Các Entry Points (Entry Points)
- **Web API**: `app/main.py` là entry point chính khởi chạy FastAPI server. Quản lý luồng `gen_frames` để stream video và các API cho Enrollment/Check-in.
- **Scripts**: 
    - `run_app.py`: Script khởi chạy nhanh ứng dụng.
    - `scripts/benchmark.py`: Kiểm tra hiệu năng hệ thống.

## 5. Các lớp Service & Module (Service Layers & Modules)
- **Service Layer**: 
    - `CheckinService`: Điều phối luồng điểm danh.
    - `EnrollmentService`: Quản lý việc đăng ký nhân viên mới (5 tư thế).
- **AI/Vision Layer**: 
    - `FacePipeline`: Trừu tượng hóa quy trình AI phức tạp thành một lời gọi hàm `process()`.
    - `OnnxModel`: Lớp cơ sở để quản lý các mô hình ONNX thông qua ONNXRuntime.

## 6. Hệ thống Utility (Utility Modules)
- `app/utils/image_ops.py`: Chứa các hàm vẽ overlay (Corner rect, Face guide, Feedback).
- `app/core/logger.py`: Hệ thống log tùy chỉnh theo module.
- `app/configs/setting.py`: Tải cấu hình từ `config.yaml` và quản lý thông qua đối tượng `settings`.

## 7. Đồ thị gọi hàm & Phụ thuộc (Function Call Graph & Dependencies)
`app/main.py` -> `CheckinService` -> `FacePipeline` -> `SCRFDDetector`/`LivenessCheck`/`FaceEmbedder`
`app/main.py` -> `EnrollmentService` -> `FacePipeline`
`CheckinService` -> `Matcher` -> `FaissDB`
`CheckinService` -> `AntiSpamService` -> `CheckinRepository`

**Nhận xét**: Phụ thuộc hiện tại khá chặt chẽ vào `FacePipeline`. `app/main.py` đang giữ quá nhiều logic điều phối hiển thị.

## 8. Các vấn đề tồn tại & Đề xuất Refactor (Issues & Refactoring Suggestions)

### Logic trùng lặp (Repeated Logic)
- **Detection**: Cả `main.py`, `FacePipeline` và `EnrollmentService` đều có code gọi trực tiếp `pipeline.detector.detect(frame)`. 
    - *Đề xuất*: Chỉ nên gọi qua `FacePipeline` hoặc có một module trung gian quản lý cache kết quả detection trong cùng một frame.
- **Drawing**: Logic vẽ overlay và text đang nằm rải rác.
    - *Đề xuất*: Gom vào một lớp `Visualizer` hoặc `UIOverlayManager`.

### Magic Numbers (Cấu hình cứng)
- Ngưỡng Liveness (0.2), Interval xử lý (0.5s), và các thông số Face Guide đang bị hardcoded hoặc rải rác.
    - *Đề xuất*: Chuyển toàn bộ vào `config.yaml` và truy cập thông qua `settings`.

### Rò rỉ trừu tượng (Abstraction Leaks)
- `app/main.py` truy cập sâu vào `pipeline.detector` để lấy kết quả detection phục vụ UI.
    - *Đề xuất*: `FacePipeline` nên cung cấp một phương thức nhẹ (lightweight) chỉ để detect khuôn mặt phục vụ UI.

### Hiệu năng (Performance)
- Việc encode JPEG (`cv2.imencode`) và xử lý AI đang nằm chung trong vòng lặp `gen_frames`.
    - *Đề xuất*: Sử dụng một thread riêng để xử lý AI (Slow path) và một thread chỉ để stream UI (Fast path), giao tiếp qua buffer/queue để không làm giảm FPS của UI.

### Quản lý trạng thái (State Management)
- Biến global `last_result` trong `main.py` dùng để lưu trạng thái phản hồi UI.
    - *Đề xuất*: Sử dụng một hệ thống pub-sub đơn giản hoặc một class `SessionManager` để quản lý trạng thái sạch sẽ hơn.

# Project Todo List - Internal Checkin System

## Phase 1: Foundation & Core (Laptop Demo)

### 1. Foundation

- [x] Định nghĩa các kiểu dữ liệu chính trong `app/core/types.py` (`FaceBox`, `FaceResult`, `DetectionResult`).
- [x] Xây dựng `OnnxModel` wrapper trong `app/core/onnx_model.py` để quản lý session và provider (CPU/CUDA).
- [x] Thiết lập hệ thống Logger trong `app/core/logger.py`.

### 2. Capture (Input Layer)

- [x] Hoàn thiện `CameraService` trong `app/capture/camera_service.py` sử dụng OpenCV.
- [x] Triển khai `FrameBuffer` để quản lý luồng ảnh input.

### 3. Vision - Face Detection (SCRFD)

- [x] Triển khai `SCRFDDetector` trong `app/vision/detector.py`.
- [x] Viết logic giải mã (decoder) cho SCRFD (strides 8, 16, 32).
- [x] Triển khai Non-Maximum Suppression (NMS).
- [x] Xử lý Coordinate Scaling (từ input model về original frame).
- [x] **Xác minh**: Script test detector với ảnh mẫu và hiển thị kết quả. (viết script test và lệnh run, user tự test và ghi lại kết quả)

### 4. Vision - Preprocessing (Alignment)

- [x] Triển khai `FaceAligner` trong `app/vision/alignment.py` dựa trên code từ `insightface_utils/face_align.py`.
- [x] Đảm bảo align đúng kích thước 112x112 cho MobileFaceNet.

### 5. AI - Liveness & Embedding

- [x] Triển khai `LivenessCheck` (MiniFASNetV2) trong `app/ai/liveness.py`.
- [x] Triển khai `FaceEmbedder` (MobileFaceNet/ArcFace) trong `app/ai/embedder.py`.
- [x] **Xác minh**: Kiểm tra vector embedding của cùng một người qua các frame khác nhau (cosine similarity).

### 6. Recognition & Storage

- [x] Xây dựng `FaissDB` trong `app/recognition/faiss_db.py`.
- [x] Quản lý ID Mapping (mapping giữa FAISS index và Employee ID).
- [x] Triển khai `Matcher` để so khớp và trả về kết quả nhận diện.

### 7. Metadata Storage (SQLite)

- [x] Thiết kế Schema cơ sở dữ liệu (Bảng `employees`, `checkin_logs`).
- [x] Triển khai `SQLiteDB` trong `app/storage/sqlite_db.py` để quản lý kết nối.
- [x] Xây dựng `EmployeeRepository` để quản lý thông tin nhân viên (CRUD).
- [x] Xây dựng `CheckinRepository` để lưu trữ lịch sử điểm danh.
- [x] **Xác minh**: Script khởi tạo database và thực hiện các thao tác lưu/truy vấn mẫu.

### 8. Pipeline Integration

- [x] Hoàn thiện `FacePipeline` trong `app/pipeline/face_pipeline.py`.
- [x] Tích hợp các bước: Detect -> Align -> Liveness -> Embedding.

### 9. Business Services

- [x] Triển khai `EnrollmentService`: logic đăng ký (kết hợp Pipeline, FAISS và SQLite).
- [x] Triển khai `CheckinService`: logic điểm danh (kết hợp Pipeline, Matcher và ghi log SQLite).
- [x] Triển khai `AntiSpamService`: tránh điểm danh lặp lại trong thời gian ngắn dựa trên lịch sử SQLite.

### 10. Web UI & API (Backend-Focused)

- [x] Xây dựng FastAPI server làm backend.
- [x] Phát triển Web UI đơn giản để hiển thị stream camera và kết quả nhận diện.
- [x] Tối ưu hóa hiệu năng hiển thị (FPS) bằng cách tách biệt Detection và Full AI Processing.
- [x] Nâng cấp giao diện người dùng (Success Banner, Recent History Panel).
- [x] Triển khai Corner-only Frame cho việc nhận diện khuôn mặt mượt mà.
- [x] Cải tiến bố cục UI 3 cột: Enrollment (Trái) - Camera (Giữa) - Results (Phải).
- [x] Tích hợp thông báo thành công trực tiếp vào bảng Live Result (thay vì overlay video).
- [x] Thực hiện dọn dẹp toàn bộ dữ liệu database và vector index để kiểm thử lại từ đầu.

## Phase 2: Optimization & Raspberry Pi 5 Deployment

- [ ] Benchmark hiệu năng từng module trên Pi 5.
- [ ] Tối ưu hóa ONNX Runtime (quantization nếu cần).
- [ ] Tinh chỉnh đa luồng (Multi-threading) để tối ưu hóa CPU.
- [ ] Kiểm tra tính ổn định trong môi trường thực tế.

---

## Lessons Learned (Cập nhật sau mỗi module)

- (Chưa có)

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

### 7. Pipeline Integration

- [ ] Hoàn thiện `FacePipeline` trong `app/pipeline/face_pipeline.py`.
- [ ] Tích hợp các bước: Detect -> Align -> Liveness -> Embedding.

### 8. Business Services

- [ ] Triển khai `EnrollmentService`: logic đăng ký (lấy nhiều frame, chọn frame tốt nhất).
- [ ] Triển khai `CheckinService`: logic điểm danh (real-time).
- [ ] Triển khai `AntiSpamService`: tránh điểm danh lặp lại trong thời gian ngắn.

### 9. Web UI & API (Backend-Focused)

- [ ] Xây dựng FastAPI server làm backend.
- [ ] Phát triển Web UI đơn giản để hiển thị stream camera và kết quả nhận diện.

## Phase 2: Optimization & Raspberry Pi 5 Deployment

- [ ] Benchmark hiệu năng từng module trên Pi 5.
- [ ] Tối ưu hóa ONNX Runtime (quantization nếu cần).
- [ ] Tinh chỉnh đa luồng (Multi-threading) để tối ưu hóa CPU.
- [ ] Kiểm tra tính ổn định trong môi trường thực tế.

---

## Lessons Learned (Cập nhật sau mỗi module)

- (Chưa có)

# Tiến Độ Dự Án — Internal_Checkin

Ngày: 2026-02-28

## **Tổng Quan**

Đã triển khai và kiểm thử thành công flow nhận diện realtime (CHECKIN-like):

- Camera → Detect (SCRFD ONNX / fallback Haar) → Liveness (MiniFASNet ONNX) → Embedding (MobileFaceNet ONNX) → Matching/Checkin (nếu có DB).
- Môi trường: chạy trên máy phát triển (Windows) với virtualenv; ONNX Runtime được sử dụng khi có sẵn.

## **Những thành quả đã đạt**

- Tích hợp và load 3 mô hình ONNX từ `models/`:
  - `scrfd_500m_bnkps.onnx` (detector)
  - `MiniFASNetV2.onnx` (liveness)
  - `w600k_mbf.onnx` (embedder)
- Xây dựng abstraction `app/core/OnnxModel` để khởi tạo session và đo thời gian infer.
- Hoàn thiện pipeline cơ bản trong `app/pipeline/face_pipeline.py` thực hiện detect → align → liveness → embed.
- Triển khai fallback detector (OpenCV Haar) nếu detector ONNX không trả kết quả.
- Thực hiện `EmbeddingDB` với load/save (`data/embeddings.pkl`) và tìm kiếm cosine similarity.
- Thêm `AntiSpam` để chặn checkin trùng lặp trong cửa sổ thời gian (mặc định 60s).
- Triển khai `EnrollmentService` (tính trung bình embedding từ nhiều frame) và `CheckinService` (match + anti-spam + trigger).
- Thêm logging chi tiết (DEBUG/INFO) và xử lý cleanup (signal/KeyboardInterrupt) trong `app/main.py`.
- Đã chạy thử realtime: chương trình phát hiện mặt, tính liveness, trích embedding; logs cho thấy infer times hợp lý (thường < 30ms per model trên hệ dev).

## **Bằng chứng (mẫu log)**

Ví dụ trích từ terminal khi chạy `python -u -m app.main`:

```
2026-02-28 20:05:45,949 [INFO] OnnxModel: Loaded ONNX model models/scrfd_500m_bnkps.onnx in 0.021s
2026-02-28 20:05:45,962 [INFO] OnnxModel: Loaded ONNX model models/MiniFASNetV2.onnx in 0.012s
2026-02-28 20:05:45,991 [INFO] OnnxModel: Loaded ONNX model models/w600k_mbf.onnx in 0.029s
2026-02-28 20:12:41,809 [DEBUG] FaceDetector: onnx detector infer took 14.0ms
2026-02-28 20:12:41,820 [DEBUG] FacePipeline: detect returned 1 faces in 25.0ms
2026-02-28 20:12:41,831 [DEBUG] FaceEmbedder: embedder infer took 9.7ms
2026-02-28 20:12:41,831 [INFO] FacePipeline: face processed: bbox=(298,236,537,475) liveness=True embedding=present time_ms=10.7
```

## **Vấn đề hiện tại**

- Không có hành động `CHECKIN` mặc dù embedding được tính: nguyên nhân là `EmbeddingDB` trống (chưa có bản ghi enroll) → không có match.
- Khi người dùng đóng terminal thô bạo (đóng cửa sổ terminal), OpenCV window có thể trở thành orphan và không bị đóng ngay (giải pháp đã thêm signal handlers nhưng hệ điều hành đôi khi không chạy handler khi terminal bị kill thô bạo).
- Decoding output của SCRFD ONNX hiện dùng heuristic thô — cần decode chính xác theo output format model để tăng độ tin cậy của detection/score/landmarks.
- Một số chỗ còn thiếu: UI/interaction để enroll nhanh (từ camera), endpoint API để gửi checkin, và tests tĩnh cho từng module.

## **Hướng và các việc cần làm tiếp (ưu tiên)**

1. Thêm phương thức enroll nhanh trên camera: khi nhấn phím `e` (hoặc UI) yêu cầu nhập `employee_id` và lưu embedding hiện tại vào `data/embeddings.pkl` bằng `EmbeddingDB.add`.
2. Thêm test script hoặc command `scripts/seed_demo_embeddings.py` để chèn vài bản ghi demo giúp kiểm thử checkin local.
3. Cải thiện decoder SCRFD ONNX: phân tích đúng tensor output (bbox, score, landmark), chuẩn hóa to original image coords.
4. Thêm logging/metrics cho anti-spam và các sự kiện checkin (ghi vào `data/logs` hoặc console).
5. Viết bộ test unit cho: detector fallback, aligner, embedder (faked model), `EmbeddingDB.search`.

## **Việc dài hạn / backlog**

- Tối ưu memory/CPU cho Raspberry Pi 5 (thử ONNX Runtime thread config, quantized models, giảm CMA RAM reservation).
- Thêm chế độ Read-Only filesystem & phân vùng `rw` cho data trên image deployment (theo yêu cầu MLRS).
- Tích hợp API server để gửi sự kiện checkin đến hệ thống HR.
- Giao diện frontend / UI hiển thị checkin realtime.

## **Cách tái tạo (quick start)**

1. Kích hoạt virtualenv: `& .icienv\Scripts\Activate.ps1` (Windows PowerShell)
2. Chạy realtime: `python -u -m app.main` (mở camera, nhấn ESC để dừng)
3. Để test ảnh tĩnh: `python -m app.main path\to\image.jpg`

## **Files đã thay đổi/quan trọng**

- `app/main.py` — entrypoint; model loader; cleanup handlers; debug logging
- `app/core/onnx_model.py` — wrapper onnx + logging
- `app/pipeline/face_pipeline.py` — xử lý detect→align→liveness→embed
- `app/vision/detector.py` — ONNX detector fallback Haar
- `app/ai/liveness.py` — MiniFASNet inference wrapper
- `app/ai/embedder.py` — MobileFaceNet inference wrapper
- `app/recognition/embedding_db.py` — lưu/truy xuất embedding
- `app/services/*.py` — enrollment, checkin, anti_spam
- `tasks/progress.md` — (file này)

## **Next actions đề xuất (tôi có thể làm tiếp ngay)**

- (A) Thêm phím `e` để enroll ngay từ camera và lưu `employee_id`. (Ưu tiên)
- (B) Tạo script seed demo embeddings để kích hoạt checkin test. (Nhanh)
- (C) Tinh chỉnh SCRFD decoder cho output ONNX chính xác. (Quan trọng cho production)

Vui lòng chọn hành động bạn muốn tôi thực hiện tiếp (A/B/C) hoặc yêu cầu chi tiết khác.

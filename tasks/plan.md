# Kế Hoạch Công Việc — Internal_Checkin

Ngày: 2026-02-28

Mục tiêu: Hoàn thiện hệ thống Checkin bằng FaceID (Flow Enrollment + Flow Checkin) dùng FAISS làm vector DB, tích hợp ONNX models, hoàn chỉnh flow realtime và cung cấp UI PoC trên laptop.

---

## Tổng quan các nhóm công việc (high-level)

1. Sử dụng FAISS làm VectorDB và thay thế/hoàn thiện `EmbeddingDB` hiện tại.
2. Hoàn thiện flow Enrollment (camera multi-frame, quality filter, liveness, embedding, lưu vào FAISS).
3. Hoàn thiện flow Checkin realtime (detect → track → anti-spam → liveness → embed → match → event).
4. Thêm tính năng enroll nhanh từ camera (phím `e` hoặc UI) và script seed demo embeddings.
5. Cải thiện decoder SCRFD ONNX để lấy bbox/score/landmark chính xác.
6. Thêm logging/metrics, persist logs vào `data/logs/` và hiển thị sự kiện checkin.
7. Viết unit tests cho module cốt lõi.
8. Tối ưu hoá cho Raspberry Pi (thread config, model quantization, memory audit).
9. Chuẩn bị deployment: Read-Only FS + rw partition cho data.
10. UI PoC cho laptop (đặt làm cuối cùng, mục đích demo/PoC).

---

## Chi tiết tasks, phụ thuộc và ước lượng (ước lượng tương đối)

1. Integrate FAISS as VectorDB (2-4d)

- Mô tả: Thêm dependency `faiss-cpu`, tạo wrapper `app/recognition/faiss_db.py` với API: `load()`, `save()`, `add(employee_id, vector)`, `search(vector, top_k)`.
- Phụ thuộc: None.
- Kết quả chấp nhận: Tìm kiếm cosine gần nhất trả về id+score; persist index + id->meta mapping trên disk.

2. Replace EmbeddingDB with FAISS-backed store (1-2d)

- Mô tả: Thay `app/recognition/embedding_db.py` hoặc thêm lớp mới sử dụng FAISS, giữ backward-compatible API.
- Phụ thuộc: task (1).
- Kết quả chấp nhận: `CheckinService` dùng FAISS để trả `eid, score` và `EmbeddingDB.add` lưu cả index và metadata.

3. Enrollment flow (2-3d)

- Mô tả: Implement `EnrollmentService` nâng cấp để:
  - Chụp 5--10 frame, quality filter (blur, size), liveness check, alignment, embed,
  - Trung bình embedding từ frames và lưu vào FAISS cùng metadata.
- Phụ thuộc: task (1),(2),(5).
- Kết quả chấp nhận: Sau enroll, database có entry; chạy checkin gần như chắc match.

4. Fast enroll from camera & seed script (0.5-1d)

- Mô tả: Khi chạy camera, nhấn `e` → prompt `employee_id` → capture N frames → enroll.
- Thêm `scripts/seed_demo_embeddings.py` để tạo 2-3 employee demo cho test.

5. Improve SCRFD ONNX decoder (2-4d)

- Mô tả: Nghiên cứu output của `scrfd_500m_bnkps.onnx`, viết decoder để lấy bbox, score, landmark; scale coords về kích thước frame gốc; loại bỏ các heuristic thô.
- Phụ thuộc: model file + onnx runtime.

6. Logging & metrics (0.5-1d)

- Mô tả: Ghi logs checkin, anti-spam events, errors vào `data/logs/checkin.log` (rotating) + console; thêm counters (fps, avg inference ms) có thể in mỗi N giây.

7. Unit tests (1-2d)

- Mô tả: Tạo `tests/` cho detector fallback, aligner, embedder (mock model), FAISS wrapper, EmbeddingDB.search.

8. Optimize for Raspberry Pi (2-5d exploratory)

- Mô tả: Tune `onnxruntime` threads, thử quantized models, giảm memory usage, đưa profiling numbers.
- Phụ thuộc: access to RPi hardware for full validation.

9. Read-Only FS / deployment prep (1-2d)

- Mô tả: Document steps & provide quick script/README to configure OverlayFS/Overlay on Raspbian image or partitioning suggestions.

10. API server & UI PoC (3-7d)

- Mô tả: Small Flask/FastAPI endpoint to accept checkin events, and a simple Tkinter/Flask-based UI to show camera, enroll, and checkin list. (UI as final demo item.)

---

## Roadmap và thứ tự thực hiện (giai đoạn ngắn hạn → trung hạn → dài hạn)

- Sprint 1 (immediate, 3–5 ngày):
  1. Integrate FAISS & FAISS-backed DB
  2. Replace EmbeddingDB
  3. Implement camera `e` enroll + seed script
  4. Add logging/metrics

- Sprint 2 (next, 4–7 ngày):
  1. Improve SCRFD decoder
  2. Harden Enrollment flow (quality filter)
  3. Unit tests + CI sanity

- Sprint 3 (PoC/ops, 5–10 ngày):
  1. Optimize models/threads for RPi
  2. Read-only FS deployment guidance
  3. API server integration
  4. UI PoC for laptop demo

---

## Acceptance criteria (MVP for PoC)

- FAISS DB can store N embeddings (persisted) and return top-1 with score.
- Enrollment: user can enroll via camera (`e`) and newly enrolled id can be matched within same session.
- Checkin: when a known face appears, system logs `CHECKIN: <id> score=<score>` and anti-spam prevents duplicates within 60s.
- System runs realtime on laptop with steady inference times (each model < 50ms typical).

---

## Next immediate actions (I will do if bạn đồng ý)

1. Implement FAISS wrapper and integrate into project (`app/recognition/faiss_db.py`) — tôi có thể bắt đầu ngay.
2. Thêm tính năng enroll nhanh (`e`) và `scripts/seed_demo_embeddings.py` để bạn thử trong 15–30 phút.

Vui lòng xác nhận bạn muốn tôi bắt đầu với hành động nào (1 hoặc 2; tôi khuyến nghị bắt đầu với FAISS integration).

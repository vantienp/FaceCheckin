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

---

### 2026-03-01 — FAISS Integration (in-progress)

- **Task**: Integrate FAISS as VectorDB and replace `EmbeddingDB` with FAISS-backed store (backward-compatible).
- **Files added/changed**:
  - `app/recognition/faiss_db.py` — new FAISS wrapper with `load()`, `save()`, `add(employee_id, vector)`, `search(vector, top_k)`; persists `faiss.index` and `faiss_meta.pkl` under `data/`.
  - `app/recognition/embedding_db.py` — updated to use `FaissDB` when available; falls back to original pickle-based store for environments without FAISS. Maintains compatibility: `search(vector)` returns `(eid, score)` for `top_k==1`.
- **Result**: FAISS-backed search returns cosine similarity (via normalized inner-product). Index + id->meta mapping are persisted to disk.
- **Notes**: `requirements.txt` already contains `faiss-cpu`. Please run `pip install -r requirements.txt` in the project's virtualenv to ensure `faiss` is available.

Next steps: run quick local smoke test (seed a few embeddings and query) and then update `CheckinService` (if any adjustments needed) to retrieve `(eid,score)` from `EmbeddingDB.search`.

### 2026-03-01 — SCRFD decoder implemented

- **Task**: Improve SCRFD ONNX decoder to correctly decode bbox, score, landmarks and map to original image coordinates.
- **Files added/changed**:
  - `app/vision/scrfd_decoder.py` — new decoder implementing letterbox resize, anchor-grid decoding for strides [8,16,32], sigmoid on scores, NMS, and reverse-transform to original image pixels.
  - `app/vision/detector.py` — updated to use letterbox -> model infer -> `decode_scrfd()` pipeline when an ONNX model is available (falls back to Haar cascade when needed).
- **Result**: Detector now returns `FaceBox` objects with `bbox`, `landmark`, and `score` in original image pixel coordinates. Configurable thresholds are used in the decoder call.
- **Notes**: This completes task (5). Next is task (3) — implement upgraded `EnrollmentService` to capture multiple frames, apply quality filters + liveness, average embeddings and persist to FAISS.

### 2026-03-01 — EnrollmentService implemented

- **Task**: Implement enrollment flow: capture 5--10 frames, quality filter (blur, size), liveness, alignment, embed, average embeddings, save to FAISS-backed DB.
- **Files added/changed**:
  - `app/services/enrollment_service.py` — new service with `enroll_from_camera(employee_id, ...)` and `enroll_from_frames(employee_id, frames)`; applies blur & size filters, `LivenessChecker`, `FaceEmbedder`, alignment via `face_cropper.align_face`, averages embeddings and calls `EmbeddingDB.add` (FAISS-backed when available).
- **Result**: After enroll, DB receives an entry for `employee_id` (persisted in FAISS index + id mapping). Enrollment requires collecting sufficient good frames; logs indicate success/failure with counts and timestamps.
- **How to use (example)**:

```python
from app.services.enrollment_service import EnrollmentService
from app.vision.detector import FaceDetector
from app.ai.embedder import FaceEmbedder
from app.ai.liveness import LivenessChecker
from app.recognition.embedding_db import EmbeddingDB

db = EmbeddingDB()
db.load()
det = FaceDetector(model=None)  # pass OnnxModel for real detector
embedder = FaceEmbedder(model=None)
live = LivenessChecker(model=None)
svc = EnrollmentService(det, embedder, live, db)
success, vec = svc.enroll_from_camera('emp123', cam_index=0, required_frames=7)
print('enrolled', success)
```

Next: run a local smoke test to enroll a demo employee and verify `CheckinService` matches them. (I can run this locally if you want.)

### 2026-03-01 — Smoke test (GUI enroll/check-in)

- **Action**: Started the GUI and performed on-camera enroll attempts (Register → camera capture) and attempted check-in.
- **Result**: Enrollment attempts logged failures: `Enrollment failed: insufficient quality frames (0) for <employee_id>` — no code exceptions; the service correctly ran but rejected captured frames based on quality filters.
- **Likely causes**:
  - Camera framing/lighting: face not detected by detector or crops considered too blurry/small.
  - Defaults: `required_frames=7`, `blur_threshold=100.0`, `min_face_width=64` — may be strict for quick demo.
- **Options**:
  1. Retry the GUI enroll ensuring face is centered, well-lit, and holding still for a short period.
  2. Run enroll with fewer `required_frames` or lower `blur_threshold` (I can add a UI control or change defaults for demo).
  3. Use `scripts/seed_demo_embeddings.py` to create demo entries without camera.

I can (a) retry interactively with you, (b) relax thresholds for demo runs, or (c) add a seed script. Which do you prefer?

### 2026-03-01 — GUI plan & implementation (Register / Check-in)

- **Goal**: Provide a lightweight demo UI (Tkinter) to perform Register (enroll) and Check-in flows without changing existing system behavior. Metadata (name → id) stored in `data/metadata.json` (JSON file) for demo only.
- **Design summary**:
  - Two input fields: `Full name`, `Employee ID`.
  - Video preview area for camera frames (uses PIL if available; falls back to simple text preview otherwise).
  - Buttons: `Register (Start)`, `Check-in (Start)`, `Stop`.
  - Status label showing current operation.
  - Background threads handle camera operations; UI updated via `tk.after` (thread-safe pattern).
- **Integration**:
  - `Register` uses `EnrollmentService.enroll_from_camera(...)` (no internal system changes). On success, `EmbeddingDB.add` is called by the service and metadata saved to `data/metadata.json`.
  - `Check-in` opens camera, runs `FacePipeline.process(frame)` and queries `EmbeddingDB.search`. On match, UI is populated with `Employee ID` and `Full name` (if present in `metadata.json`).
- **Files added**:
  - `app/ui/gui.py` — Tkinter application and `MetadataStore` (JSON-backed).
- **How to run**:

```powershell
pip install -r requirements.txt  # make sure pillow installed if you want embedded preview
python -m app.ui.gui
```

- **Notes / constraints**:
  - No changes made to existing core services or DB code; metadata is a separate JSON used only by the GUI demo.
  - If `Pillow` is missing, the preview will fallback to a textual frame indicator; installing `Pillow` improves UX.

### 2026-03-01 — GUI preview always on (update)

- **Change**: The GUI now opens the camera preview immediately on app start (preview thread) and draws detection boxes. `Register` and `Check-in` use the live preview frames: clicking `Register` collects N frames from the live preview buffer and then calls the enrollment routine; clicking `Check-in` runs matching against live frames. This avoids the race where enrollment completed before the user could position.
- **Files changed**: `app/ui/gui.py` (preview loop, overlay, buffer, register/checkin updated).
- **Next**: Please retry the interactive enroll flow (open GUI, position face, then click `Register`). If detection remains too strict, we can (A) relax enrollment thresholds for demo, or (B) add a quick "Demo mode" toggle to skip blur checks.

### 2026-03-02 — Debugging UI freeze and camera preview

- **Reported issues**: On some machines the GUI became unresponsive when starting, camera indicator lit but preview not shown; mouse showed busy spinner; multiple camera threads suspected; enrollment immediately failed because frames were not collected.

- **Analysis**:
  - The GUI was performing expensive image conversion and resizing on the Tkinter main thread at high frequency which can block the event loop and make the window unresponsive.
  - There was a single camera thread capturing frames, but heavy per-frame processing (detection + image conversion) was sometimes scheduled on the main thread, causing UI stalls.
  - Enrollment and check-in correctly run in background threads but read from the shared latest frame; race conditions were guarded with locks. Multiple camera threads were prevented by design, but earlier iterations created extra preview threads — current implementation now ensures a single camera thread.

- **Fixes applied (2026-03-02)**:
  - Moved face detection into the single camera thread (background) and limited main-thread work to drawing boxes and converting a lower-resolution preview image.
  - Reduced preview update frequency to ~10 FPS and preview resolution to 320x240 to lower main-thread CPU usage.
  - Added a small thread-safe `FrameBuffer` and locks to avoid concurrent access issues.
  - Relaxed enrollment defaults to make demo enrollment easier: `required_frames=5`, `min_face_width=48`, `blur_threshold=10`.

- **Files changed**:
  - `app/ui/gui.py` — reorganized camera preview loop, single camera thread, main-thread safe rendering at lower frequency.
  - `app/services/enrollment_service.py` — relaxed defaults for demo.

### 2026-03-02 — Fix detector Haar fallback bug

- **Issue**: Haar cascade fallback referenced `gray` variable that was undefined in the code path, causing detection to raise and return no faces; this explains why no bbox drawn and enrollment saw zero quality frames.
- **Fix**: Initialize `gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)` safely and guard Haar detection on availability of `gray`. Added try/except to avoid NameError.
- **Files changed**:
  - `app/vision/detector.py` — fixed Haar fallback and added robust handling.

Please restart the GUI and try registering again. If enrollment still fails, I'll add short debug counters displayed in the UI showing "frames seen / faces detected" to help diagnose further.

Please retry `python -m app.ui.gui` and report whether the preview appears and the UI remains responsive. If the problem persists, provide the terminal output (any exceptions) and I'll iterate further.

## 2026-03-02 — Face selector & landmark alignment integration

- **Task**: Add a face selection heuristic and a landmark-based alignment module to improve embedding quality by choosing the best face crop and performing a canonical alignment before embedding.
- **Files added/changed**:
  - `app/vision/face_selector.py` — new heuristic selector that scores faces by area, sharpness (Laplacian variance), and frontalness (landmark symmetry). Exposes `select_faces(faces, frame, top_k=1)`.
  - `app/vision/alignment.py` — new landmark-based aligner using `cv2.estimateAffinePartial2D` to warp faces to a canonical 5-point template; falls back to bbox crop+resize when landmarks are insufficient.
  - `app/pipeline/face_pipeline.py` — updated to attempt to import the default selector module and use `selector.select_faces(...)` to pick top candidate(s) before alignment/embed.
  - `app/services/enrollment_service.py` — updated to prefer `align_landmarks` aligner when available; falls back to previous `align_face` implementation.

- **Result**: Pipeline now prefers the best face candidate and applies a landmark-driven alignment to improve embedding consistency. Enrollment uses the new aligner when present. Please run a quick smoke test (`python -m app.ui.gui`) and attempt a Register flow; observe improved match quality and fewer enrollment rejects for centered/front-facing captures.

## 2026-03-02 — Bug fixes: spurious small boxes + FAISS robustness

- **Issue**: Multiple tiny bounding boxes (often around eyes) and the risk that FAISS index/id_map become misaligned causing incorrect matches.
- **Investigation**: Followed the `docs/bug.md` checklist — examined `scrfd_decoder.py`, `app/recognition/faiss_db.py`, and `EmbeddingDB` glue. Found that tiny grid detections could survive decoding and NMS; FAISS add/search could be sensitive to array contiguity and ntotal/id_map mismatches.
- **Fixes applied**:
  - `app/vision/scrfd_decoder.py`: filter out extremely small boxes (relative to input size) before NMS to reduce spurious eye/skin detections.
  - `app/recognition/faiss_db.py`: ensure vectors passed to FAISS are contiguous (`np.ascontiguousarray`) and add an ntotal vs id_map sanity adjustment during search to avoid out-of-range lookups.

- **Result**: Decoder now removes tiny detections before NMS; FAISS add/search more robust to memory/layout issues and mapping mismatches. Please re-run a few enroll/check-in cycles and let me know if the "many small boxes" or "everyone matches the same person" issues still reproduce. If they do, I'll add per-step logging (save aligned crops, log embedding norms, print index.ntotal and id_map) to pinpoint remaining causes.

## 2026-03-02 — Debugging instrumentation enabled

- **Action**: Enabled temporary debug instrumentation to collect data useful for root-cause analysis. To turn on, set environment variable `IC_DEBUG=1` before running the app. When enabled the system will:
  - Save aligned face crops to `data/debug/` as `aligned_<ts>_<x>_<y>.jpg`.
  - Save embedding arrays (raw/pseudo) to `data/debug/` as `.npy` files and log their norms.
  - Log FAISS `ntotal` and a sample of `id_map` when performing searches.

- **Files changed**:
  - `app/pipeline/face_pipeline.py` — save aligned crops and embedding arrays when `IC_DEBUG=1` and log embedding norms.
  - `app/ai/embedder.py` — save raw/pseudo embeddings and log norms when `IC_DEBUG=1`.
  - `app/recognition/faiss_db.py` — log `index.ntotal` and `id_map` sample when `IC_DEBUG=1`.

- **How to run with debug**:

```powershell
& .icienv\Scripts\Activate.ps1
setx IC_DEBUG 1
python -u -m app.ui.gui
```

Remove the environment variable or set it to `0` to disable debug saves.

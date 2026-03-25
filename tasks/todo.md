# Tasks: Face Guide System & Multi-Pose Enrollment

## Phase 1: Face Guide & Vision Utils

- [x] Update `app/configs/config.yaml` with Face Guide parameters.
- [x] Implement `app/vision/face_selector.py` with `select_largest_face`.
- [x] Implement `app/vision/face_guide.py` with `FaceGuide` validation logic.
- [x] Update `app/utils/image_ops.py` with `draw_face_guide` and `draw_feedback`.
- [x] Integrate Face Guide into `app/main.py`'s `gen_frames`.
- [x] Verify Face Guide overlay and feedback on UI.

## Phase 2: Multi-Pose Enrollment

- [x] Update `app/ui/templates/index.html` with a 5-step enrollment UI.
- [x] Implement individual pose capture buttons and status indicators in JS.
- [x] Add `POST /enroll/capture_pose` endpoint in `app/main.py`.
- [x] Update `app/services/enrollment_service.py` to handle 5 embeddings per user.
- [x] Update `POST /enroll` (finalize) to save all captured poses to FAISS and SQLite.
- [x] Verify enrollment flow and multi-pose recognition accuracy.

## Phase 2.5: Liveness & UX Optimization

- [x] Re-enable Liveness Check in `CheckinService` (Enforced).
- [x] Disable Liveness Check in `EnrollmentService` (Audit only, due to multi-pose).
- [x] Set Liveness threshold to 0.2 for system stability testing.
- [x] Implement horizontal mirroring in `CameraService` for better UX.
- [x] Optimize console logging to show only critical info and business events.

## Phase 3: Cleanup & Optimization

- [x] Refactor `SCRFDDetector` to move decoding logic to `scrfd_decoder.py`.
- [x] Optimize overlay drawing using NumPy slicing for better FPS.

## Phase 4: Refactor repo to Backend - AI Services

### Phase 4.1: Configuration Management (Pydantic Settings)

- [x] Create `app/core/config.py` using `pydantic_settings.BaseSettings`.
- [x] Migrate settings from `app/configs/setting.py` to `app/core/config.py`.
- [x] Update `app/services/checkin_service.py` and other files to use the new config system.

### Phase 4.2: Define Data Schemas (Pydantic Models)

- [x] Create `app/api/schemas.py`.
- [x] Define request/response models for Checkin (e.g., `CheckinRequest` with image base64/multipart, `CheckinResponse`).
- [x] Define request/response models for Enrollment (e.g., `EnrollmentBatchRequest` for 5 images).
- [x] Define common models like `DetectionResponse`.

### Phase 4.3: Decouple UI/Camera from `app/main.py`

- [x] Remove `CameraService`, Jinja2Templates, and `gen_frames` from `app/main.py`.
- [x] Clean up `app/main.py` to initialize a pure FastAPI application.
- [x] Move old UI components to a separate directory (e.g., `src/demo_ui/`) to keep AI-BE clean.

### Phase 4.4: Core API Endpoints & Dependency Injection

- [x] Create `app/api/deps.py` for FastAPI dependency injection (providing `FacePipeline`, `FaissDB`, `SQLiteDB`).
- [x] Create `app/api/v1/endpoints/checkin.py` with `POST /api/v1/checkin/process`.
- [x] Create `app/api/v1/endpoints/enrollment.py`.
- [x] Create `app/api/v1/api_router.py` to aggregate endpoints.
- [x] Include the API router in `app/main.py`.

### Phase 4.5: Refactor Enrollment Flow (Stateless)

- [x] Update `app/services/enrollment_service.py` to process a batch of 5 images at once.
- [x] Remove in-memory state (`_temp_enrollments`) from backend.
- [x] Update `app/api/v1/endpoints/enrollment.py` to implement `POST /api/v1/enroll/batch`.

### Phase 4.6: Update Unit Tests

- [x] Refactor existing tests (`test_ai.py`, `test_pipeline.py`) to align with new project structure and class initializations.
- [x] Add new API tests using `fastapi.testclient.TestClient`.

## Phase 5: System flow (with FE, BE)

- [x] Phase 5.1: Cập nhật Data Schemas hỗ trợ `image_url` và `images_urls`.
- [x] Phase 5.2: Xây dựng `app/utils/network_ops.py` tải ảnh async (httpx + numpy + cv2).
- [x] Phase 5.3: Refactor Endpoints sang `async def` và hỗ trợ URL.
- [x] Phase 5.4: Quản lý `AsyncClient` qua Dependency Injection trong `app/api/deps.py`.
- [x] Phase 5.5: Cấu hình `num_threads` tối ưu cho 4 vCPU.

## Phase 6: UI ReactJS test internal

- [x] Phase 6.1: Backend - Loại bỏ Base64 khỏi schemas/endpoints, chỉ giữ URL. Thêm endpoint hỗ trợ nhận File (Multipart/form-data) và cấu hình CORS.
- [x] Phase 6.2: Khởi tạo project React (Vite) trong thư mục `frontend/`.
- [x] Phase 6.3: Xây dựng Component Camera và logic Face Guide (50% overlay) trên FE.
- [x] Phase 6.4: Triển khai luồng Check-in gửi file trực tiếp từ FE.
- [x] Phase 6.5: Triển khai luồng Enrollment Wizard (5 bước capture) gửi batch file từ FE.
- [x] Phase 6.6: Refactor UI sang Light Mode & Modern Style (Shadows, Rounded corners).
- [x] Phase 6.7: Tối ưu Camera (Mirroring, Brightness filter, UI Overlay chuyên nghiệp).
- [x] Phase 6.8: Tái thiết kế UI/UX theo tiêu chuẩn Pro Max (Bento Grid, Glassmorphism Lite, Scanning Animation).
- [x] Phase 6.9: Tái cấu trúc bố cục 3 cột song song (Side-Main-Side), tối ưu 16:9, làm đẹp Button và Form theo phong cách Dashboard chuyên nghiệp.

## Phase 7: Integrate with Internal System & Quality Control

### Phase 7.1: Base64 Integration & Optimization

- [x] Cập nhật Data Schemas hỗ trợ lại `image_base64` và `images_base64` (list).
- [x] Xây dựng hàm tiện ích `base64_to_cv2` trong `app/utils/image_ops.py`.
- [x] Refactor endpoints `POST /process` và `POST /batch` để xử lý Base64 ưu tiên.
- [ ] Kiểm tra khả năng xử lý payload Base64 dung lượng lớn.

### Phase 7.2: API Consolidation & FE Pre-processing

- [x] Tài liệu hóa đặc tả API Base64 cho phía IS.
- [x] Tinh gọn API (Chỉ hỗ trợ Base64), loại bỏ hoàn toàn URL và Multipart File khỏi source code.
- [x] Tối ưu hoá ảnh gửi qua API bằng cách Crop ảnh về 640x640 trên Frontend và nén JPEG 85%.

### Phase 7.3: Backend Cleanup & Standardization

- [x] Dọn dẹp mã nguồn: Xóa thư mục `app/integration/` và file `is_api_client.py`. Lưu trữ và dọn dẹp các module cũ (URL/Multipart) vào thư mục archive/ngừng hỗ trợ.
- [x] Chuẩn hóa Types & Enums: Định nghĩa `CheckinStatus` và `EnrollmentStatus` (Enum).
- [x] Refactor Service Layer: Chuyển đổi các hàm xử lý trả về Pydantic Models thay vì Dict.

### Phase 7.4: Concurrency & Error Handling

- [x] Triển khai Hệ thống Xử lý Lỗi toàn cục (Global Exception Handler) và Custom Exceptions.
- [x] Tối ưu hóa Concurrency: Sử dụng `asyncio.Semaphore(2)` và `run_in_threadpool` cho AI Pipeline.
- [x] Cấu hình ONNXRuntime thread (`intra_op`, `inter_op`) tối ưu cho 4 vCPU.

### Phase 7.5: Admin Panel & Data Management

- [x] Xây dựng các API Admin: Liệt kê nhân viên, Xóa nhân viên (SQLite + FAISS), Truy xuất Logs đầy đủ.
- [x] Phát triển Tab Settings/Admin trên Frontend React để quản lý dữ liệu trực quan.
- [x] Kiểm tra tính toàn vẹn dữ liệu khi thực hiện xóa/sửa nhân viên từ Admin Panel.

### Phase 7.6: UI/UX Refinement & Bug Fixes

- [x] Sửa lỗi UI: Hiển thị đúng Score (thay vì NaN%) và đồng bộ mapping giữa FE-BE.
- [x] Nâng cấp log history: Hiển thị đầy đủ trạng thái (Spam, Failed, Success) kèm chi tiết lỗi trên UI.
- [x] Tối ưu hóa trải nghiệm người dùng: Thêm hiệu ứng scanning, thông báo trạng thái realtime.

### Phase 7.7: Admin & System API Completion

- [x] Task 7.7.1: Migrate SQLite schema (Thêm `type`, `reason`, `liveness_score`).
- [x] Task 7.7.2: Refactor `CheckinRepository` & `LogSchema` để hỗ trợ dữ liệu mở rộng (Filter type, date).
- [x] Task 7.7.3: Hoàn thiện API Admin (Update User, Re-enroll).
- [x] Task 7.7.4: Triển khai API System (Config realtime, Health check, Stats).
- [x] Task 7.7.5: Phát triển UI Admin/Settings trên Frontend để quản lý logs, users và system config.
- [x] Task 7.7.6: Tích hợp API Key/Token bảo mật cho các endpoint quản trị.

### Phase 7.8: Quality Control & Final Cleanup

- [x] Task 7.8.1: SQLite Refactoring (Enable FK, Migrations for nullable employee_id, new `employee_embeddings` table).
- [x] Task 7.8.2: Implement `upsert` in `EmployeeRepository`.
- [x] Task 7.8.3: FAISS Optimization (Rebuild from SQLite logic, batch add with deferred save).
- [x] Task 7.8.4: Service Layer Standardization (Anti-spam time UTC, move magic numbers to settings).
- [x] Task 7.8.5: Concurrency Standardization (Use `asyncio.to_thread` for all AI/CPU tasks).
- [x] Task 7.8.6: Final verification and cleanup of redundant code.

### Phase 7.9: API Enhancement (Admin & System)

- [x] Task 7.9.1: Triển khai endpoint `GET /api/v1/admin/employees/{employee_id}`.
- [x] Task 7.9.2: Triển khai endpoint `GET /api/v1/admin/employees/{employee_id}/logs`.
- [x] Task 7.9.3: Triển khai endpoint `GET /api/v1/system/health/models` để kiểm tra chi tiết trạng thái AI models.

## Phase 8: Code Review & Quality Control

- [ ] Final verification of the whole system.

---

## Progress Tracking

- 2026-03-16: Plan drafted in `docs/plans/2026-03-16-face-guide-and-multi-pose-enrollment.md`.
- 2026-03-16: Initialized `tasks/todo.md` with new tasks.
- 2026-03-16: Completed Phase 1 and Phase 2 implementation.
- 2026-03-17: Fixed Enrollment UI refresh bug (page reload on form submission).
- 2026-03-24: Fixed Image Distortion in Frontend (CameraView) causing low recognition scores and enrollment failures. Enforced 1280x720 capture and robust square crop to 640x640 with 85% JPEG.

log lỗi hiện tại:

- (RESOLVED) fixed image distortion.
- UI không hiển thị score khi check-in thành công đang hiển thị là NaN%, cần hiển
- Cần log ra khi thực hiện check-in/enrollment để test thay vì chỉ log API trong terminal
- Cần có tab setting thật để xem các log có thể đc get lên UI, lịch sử check-in thành công hay thất bại.

-> cần một tab hiển thị log history đầy đủ hiển thị cả check-in, enrollment, spam, failed, đầy đủ các phần score giống như log hệ thống nếu được.
-> cho phép view database, sửa, xoá user (sửa thì sửa thông tin trong database, nếu xoá thì cần xoá trong vector database)

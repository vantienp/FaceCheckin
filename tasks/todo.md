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

- [ ] Create `app/core/config.py` using `pydantic_settings.BaseSettings`.
- [ ] Migrate settings from `app/configs/setting.py` to `app/core/config.py`.
- [ ] Update `app/services/checkin_service.py` and other files to use the new config system.

### Phase 4.2: Define Data Schemas (Pydantic Models)

- [ ] Create `app/api/schemas.py`.
- [ ] Define request/response models for Checkin (e.g., `CheckinRequest` with image base64/multipart, `CheckinResponse`).
- [ ] Define request/response models for Enrollment (e.g., `EnrollmentBatchRequest` for 5 images).
- [ ] Define common models like `DetectionResponse`.

### Phase 4.3: Decouple UI/Camera from `app/main.py`

- [ ] Remove `CameraService`, Jinja2Templates, and `gen_frames` from `app/main.py`.
- [ ] Clean up `app/main.py` to initialize a pure FastAPI application.
- [ ] Move old UI components to a separate directory (e.g., `src/demo_ui/`) to keep AI-BE clean.

### Phase 4.4: Core API Endpoints & Dependency Injection

- [ ] Create `app/api/deps.py` for FastAPI dependency injection (providing `FacePipeline`, `FaissDB`, `SQLiteDB`).
- [ ] Create `app/api/v1/endpoints/checkin.py` with `POST /api/v1/checkin/process`.
- [ ] Create `app/api/v1/endpoints/enrollment.py`.
- [ ] Create `app/api/v1/api_router.py` to aggregate endpoints.
- [ ] Include the API router in `app/main.py`.

### Phase 4.5: Refactor Enrollment Flow (Stateless)

- [ ] Update `app/services/enrollment_service.py` to process a batch of 5 images at once.
- [ ] Remove in-memory state (`_temp_enrollments`) from backend.
- [ ] Update `app/api/v1/endpoints/enrollment.py` to implement `POST /api/v1/enroll/batch`.

### Phase 4.6: Update Unit Tests

- [ ] Refactor existing tests (`test_ai.py`, `test_pipeline.py`) to align with new project structure and class initializations.
- [ ] Add new API tests using `fastapi.testclient.TestClient`.

## Phase 5: Code Review & Quality Control

- [ ] Final verification of the whole system.

---

## Progress Tracking

- 2026-03-16: Plan drafted in `docs/plans/2026-03-16-face-guide-and-multi-pose-enrollment.md`.
- 2026-03-16: Initialized `tasks/todo.md` with new tasks.
- 2026-03-16: Completed Phase 1 and Phase 2 implementation.
- 2026-03-17: Fixed Enrollment UI refresh bug (page reload on form submission).

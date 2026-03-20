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

## Phase 7: Integrate with the Internal System

- [x] Phase 7.1: Cập nhật Data Schemas hỗ trợ lại `image_base64` và `images_base64` (list).
- [x] Phase 7.2: Xây dựng hàm tiện ích `base64_to_cv2` trong `app/utils/image_ops.py`.
- [x] Phase 7.3: Refactor endpoints `POST /process` và `POST /batch` để xử lý Base64 ưu tiên.
- [ ] Phase 7.4: Kiểm tra khả năng xử lý payload Base64 dung lượng lớn.
- [x] Phase 7.5: Tài liệu hóa đặc tả API Base64 cho phía IS.
- [x] Phase 7.6: Tinh gọn API (Chỉ hỗ trợ Base64), loại bỏ hoàn toàn URL và Multipart File khỏi source code, lưu trữ tài liệu archive.

## Phase 8: Code Review & Quality Control

- [ ] Final verification of the whole system.

[/
1\. Phân tích Frontend (Kích thước capture và Chất lượng Base64)

   - Về kích thước ảnh được capture:

    Ảnh được capture khi check-in/enrollment là ảnh có kích thước đầy đủ (full size) theo

  đúng thông số output của camera, cụ thể ở đây là 1280x720 (được config trong thuộc tính

  videoConstraints của component react-webcam tại file CameraView.tsx).

    Khung face guide (hay Pro Max Overlay) mà bạn thấy trên màn hình thực chất chỉ là các

  thẻ div được dùng CSS (gradient, mask, border) phủ lên trên để làm hiệu ứng UI

  (overlay) hướng dẫn người dùng. Hàm getScreenshot() của thư viện lấy trực tiếp frame   

  hình gốc từ video stream nên không thực hiện crop ảnh theo khung guide này.

   - Về chất lượng ảnh nén (Base64):

    Trong component Webcam, thuộc tính screenshotFormat được đặt là "image/jpeg". Tuy    

  nhiên, vì không truyền thuộc tính screenshotQuality nên thư viện react-webcam sẽ dùng  

  giá trị mặc định của hàm canvas.toDataURL() là 0.92 (tức là chất lượng 92%).

    Sau khi chụp, hàm fileToBase64 ở api.ts sử dụng FileReader.readAsDataURL() để parse  

  thẳng đối tượng File sinh ra thành dạng Base64. Do vậy, Frontend của chúng ta đang giữ 

  chất lượng gốc lúc chụp (92%), hoàn toàn không có cơ chế nén xuống mức 80% trước khi   

  gửi đi.

  2. Phân tích Service AI (Cách xử lý ảnh khi nhận được từ Frontend)

  Khi ảnh Base64 được Frontend gửi lên API (/checkin/process hoặc /enroll/batch), Backend

  sẽ có các luồng xử lý (pipeline) rất rõ ràng để đưa vào AI:

   1. Decode Base64: Tại file app/utils/image_ops.py, hàm base64_to_cv2 sử dụng

      cv2.imdecode để giải mã trực tiếp chuỗi Base64 thành mảng numpy (ma trận màu BGR). 

      Ảnh thu được ở bước này vẫn là toàn cảnh khung hình 1280x720.

   2. Phát hiện khuôn mặt (Detection): Toàn bộ ảnh 1280x720 được truyền cho model dò tìm 

      khuôn mặt (SCRFD). Model này sẽ quét toàn cảnh và trả về Bounding Box (khung tọa độ

      khuôn mặt) và Landmarks (5 điểm đặc trưng: 2 mắt, mũi, 2 khóe miệng). Nếu có nhiều 

      khuôn mặt trong ảnh, AI sẽ tự động gọi hàm select_largest_face để chọn ra khuôn mặt

      to nhất.

   3. Căn chỉnh và Crop (Alignment & Cropping): Đây là bước quan trọng nhất. AI không    

      crop thẳng theo khung hình vuông/chữ nhật của Bounding Box. Thay vào đó, class     

      FaceAligner (ở app/vision/alignment.py) sử dụng 5 điểm landmarks kết hợp thuật toán

      biến đổi affine (SimilarityTransform của skimage) để căn chỉnh lại khuôn mặt (xoay 

      cho 2 mắt nằm ngang hàng, đúng chuẩn template). Trong quá trình tính toán ma trận  

      này, ảnh cũng tự động được crop thẳng về kích thước 112x112 pixel bằng hàm

      cv2.warpAffine().

   4. Vào mạng Neural (Liveness & Embedder): Chính bức ảnh khuôn mặt đã được crop và căn 

      chuẩn tỉ lệ kích thước 112x112 này (biến aligned_face) mới được đưa tiếp vào mạng  

      nơ-ron:

      - Truyền cho LivenessCheck (MiniFASNetV2) để kiểm tra spoofing (chống giả mạo).    

      - Truyền cho FaceEmbedder (MobileFaceNet) để trích xuất ra embedding (vector đặc   

        trưng) thực hiện đối chiếu khuôn mặt.

  💡 Tóm lại:

  Frontend chụp ảnh rộng, chất lượng cao 1280x720 -> BE lấy ảnh quét tìm mặt -> Tự động  

  cắt + xoay mặt về chuẩn 112x112 -> Đưa vào các model kiểm tra cuối cùng. Toàn bộ luồng 

  không bị cản trở hay crop sai lệch bởi UI face guide trên Frontend.
]

---

## Progress Tracking

- 2026-03-16: Plan drafted in `docs/plans/2026-03-16-face-guide-and-multi-pose-enrollment.md`.
- 2026-03-16: Initialized `tasks/todo.md` with new tasks.
- 2026-03-16: Completed Phase 1 and Phase 2 implementation.
- 2026-03-17: Fixed Enrollment UI refresh bug (page reload on form submission).

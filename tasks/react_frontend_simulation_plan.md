# Kế hoạch Triển khai Phase 6: Frontend ReactJS (Mô phỏng & Test nội bộ)

## 1. Phân tích & Đánh giá
Việc tích hợp một thư mục `frontend/` (ReactJS hoặc NextJS) ngay trong repo này là **hoàn toàn khả thi và hợp lý** vì:
- **Tính đóng gói**: Toàn bộ hệ thống (AI-BE và mô phỏng FE) nằm chung một chỗ, dễ dàng quản lý phiên bản và đồng bộ logic API.
- **Môi trường Test**: Cho phép kiểm tra thực tế luồng gửi File (Multipart) - một kịch bản phổ biến trong tích hợp hệ thống thật, thay vì chỉ dùng Base64/URL.
- **Kiến trúc**: Sử dụng mô hình Monorepo đơn giản. Backend chạy ở cổng 8000, Frontend chạy ở cổng 3000 (Vite).

## 2. Mục tiêu Phase 6
Xây dựng một ứng dụng ReactJS thay thế cho bản demo HTML cũ, tập trung vào:
- Truy cập Camera từ trình duyệt.
- Xử lý logic Face Guide (vẽ khung hướng dẫn) trực tiếp trên Frontend.
- Gửi ảnh dưới dạng **File (Multipart/form-data)** thay vì Base64 để test khả năng xử lý của Backend.
- Test luồng Check-in (1 file) và Enrollment (5 files).

## 3. Kế hoạch triển khai chi tiết

### Phase 6.1: Backend - Hỗ trợ nhận Multipart File & Loại bỏ Base64
Hệ thống AI Service sẽ ngưng hỗ trợ nhận ảnh qua Base64 để giảm tải payload, chỉ giữ lại URL (cho sau này) và hỗ trợ thêm `UploadFile` (cho UI test hiện tại).
- **Tập tin thay đổi:** `app/api/schemas.py`, `app/api/v1/endpoints/checkin.py`, `app/api/v1/endpoints/enrollment.py`
- **Nội dung:**
    - `app/api/schemas.py`: Loại bỏ các trường liên quan đến Base64 (như `image_base64`, `image_base64_list`).
    - Các endpoint JSON hiện tại (`/process`, `/batch`) sẽ chỉ nhận URL (`image_url`, `images_urls`).
    - Thêm `POST /api/v1/checkin/process-file`: Nhận 1 file ảnh qua `Multipart`.
    - Thêm `POST /api/v1/enroll/batch-file`: Nhận List 5 file ảnh qua `Multipart`.
    - Cấu hình CORS trong `app/main.py` để cho phép React (thường chạy ở port 5173/3000) gọi API.

### Phase 6.2: Khởi tạo Project React (Vite)
- **Vị trí:** Tạo thư mục `frontend/` ở thư mục gốc.
- **Công nghệ:** React + Vite + TailwindCSS (để UI đẹp và nhanh hơn bản cũ).
- **Thư viện chính:**
    - `react-webcam`: Quản lý camera.
    - `axios`: Gọi API.
    - `lucide-react`: Icon.

### Phase 6.3: Xây dựng Component Camera & Face Guide
- **Logic:** Vẽ một lớp Overlay (Canvas hoặc CSS) lên trên component Camera với tỉ lệ 50% (như đã quy định ở Phase 5) để hướng dẫn người dùng.
- **Capture:** Chụp frame từ camera, chuyển đổi sang `Blob/File` để chuẩn bị gửi API.

### Phase 6.4: Xây dựng luồng Check-in (Simulation)
- Tự động capture frame sau mỗi khoảng thời gian (config ở FE) khi phát hiện người dùng nhấn "Start Check-in".
- Gửi file đến `/api/v1/checkin/process-file`.
- Hiển thị kết quả (Tên, Điểm tin cậy, Trạng thái liveness) ngay trên giao diện.

### Phase 6.5: Xây dựng luồng Enrollment Wizard
- Xây dựng 5 bước tương ứng với 5 tư thế: Chính diện, Cúi, Ngẩng, Trái, Phải.
- Mỗi bước cho phép capture 1 ảnh và lưu tạm vào mảng trên State của React.
- Bước cuối cùng: Nhập ID, Tên và gửi toàn bộ 5 File trong 1 request đến `/api/v1/enroll/batch-file`.

## 4. Các file dự kiến sẽ chỉnh sửa/tạo mới
- **Backend:**
    - `app/api/v1/endpoints/checkin.py` (Chỉnh sửa)
    - `app/api/v1/endpoints/enrollment.py` (Chỉnh sửa)
    - `app/main.py` (Thêm CORS middleware)
- **Frontend (Tạo mới toàn bộ trong thư mục `frontend/`):**
    - `frontend/src/components/CameraView.jsx`
    - `frontend/src/components/EnrollmentWizard.jsx`
    - `frontend/src/services/api.js`

## 5. Rủi ro và Biện pháp giảm thiểu
- **Rủi ro 1: CORS issues.** Giải pháp: Cấu hình `fastapi.middleware.cors` cho phép domain local.
- **Rủi ro 2: Dung lượng ảnh lớn.** Giải pháp: Frontend nén ảnh (JPEG quality 0.8) trước khi gửi File qua API.
- **Rủi ro 3: Xung đột tài nguyên Camera.** Giải pháp: Đảm bảo bản demo cũ không chạy song song hoặc người dùng chỉ mở 1 tab duy nhất.

## 6. Chiến lược Testing
- **Kiểm tra I/O:** Đảm bảo Backend nhận đúng số lượng file và giải mã (`cv2.imdecode`) thành công.
- **Kiểm tra tích hợp:** Chạy đồng thời BE (Python) và FE (Vite), thực hiện check-in từ camera thật.

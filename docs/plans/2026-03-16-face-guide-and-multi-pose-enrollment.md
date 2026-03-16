# Plan: Face Guide System and Multi-Pose Enrollment (2026-03-16)

## 1. Mục tiêu
Nâng cấp hệ thống Face Recognition với 2 tính năng chính:
- **Face Guide System**: Thêm khung hướng dẫn trên UI giúp người dùng căn chỉnh khuôn mặt, đảm bảo chất lượng frame tốt nhất trước khi xử lý AI.
- **Multi-Pose Enrollment**: Thay đổi quy trình đăng ký từ tự động chụp trung bình sang chụp thủ công 5 góc mặt (Frontal, Down, Up, Left, Right) để tăng độ chính xác nhận diện.

## 2. Các file cần chỉnh sửa
- `app/configs/config.yaml`: Thêm cấu hình thresholds cho Face Guide.
- `app/vision/face_guide.py` (Mới): Logic tính toán và kiểm tra vị trí khuôn mặt.
- `app/vision/face_selector.py`: Triển khai logic chọn khuôn mặt tốt nhất.
- `app/utils/image_ops.py`: Bổ sung hàm vẽ overlay mờ, khung guide và thông báo.
- `app/main.py`: Cập nhật `gen_frames` và các API endpoints (`/status`, `/enroll/capture_pose`, `/enroll`).
- `app/ui/templates/index.html`: Cập nhật UI hỗ trợ quy trình 5 bước và hiển thị feedback.
- `app/services/enrollment_service.py`: Cập nhật logic lưu 5 embedding cho 1 user.
- `app/recognition/matcher.py`: Đảm bảo matching hoạt động tốt với nhiều embedding.

## 3. Kế hoạch triển khai cụ thể

### Phase 1: Hệ thống Face Guide & Vision Utils
1.  **Cấu hình**: Thêm thông số `face_guide` (ratio=0.4, size_min=0.7, size_max=1.2, offset=0.3) vào `config.yaml`.
2.  **`face_selector.py`**: Viết hàm `select_largest_face` để lọc khuôn mặt chính xác.
3.  **`face_guide.py`**: Viết lớp `FaceGuide` thực hiện các phép tính kiểm tra vị trí khuôn mặt dựa trên tỉ lệ % frame.
4.  **`image_ops.py`**: Viết hàm `draw_face_guide` để tạo hiệu ứng làm mờ vùng ngoài và khung mảnh màu xanh ở giữa.
5.  **`main.py`**: Tích hợp kiểm tra Face Guide vào `gen_frames`. Nếu khuôn mặt không hợp lệ, hiển thị feedback và bỏ qua quy trình Check-in (giảm tải CPU).

### Phase 2: Quy trình Multi-Pose Enrollment
1.  **Frontend UI**: 
    - Chuyển form đăng ký thành quy trình Wizard 5 bước.
    - Hiển thị 5 nút/trạng thái tương ứng 5 góc mặt.
    - Thêm nút "Chụp góc mặt" (chỉ kích hoạt khi Face Guide báo OK).
2.  **Backend API**:
    - Thêm endpoint `POST /enroll/capture_pose` để xử lý và lưu tạm embedding của từng góc mặt.
    - Cập nhật `POST /enroll` để hoàn tất việc lưu 5 embedding vào FAISS và metadata vào SQLite.
3.  **Dịch vụ Enrollment**: Cập nhật `EnrollmentService` để hỗ trợ lưu danh sách embedding thay vì tính trung bình.

## 4. Rủi ro tiềm ẩn
- **Hiệu năng UI**: Việc vẽ overlay làm mờ trên Python có thể làm giảm FPS của video stream trên các thiết bị yếu (như Raspberry Pi). Cần tối ưu bằng NumPy.
- **Trải nghiệm người dùng**: Nếu các ngưỡng (threshold) của Face Guide quá khắt khe, người dùng sẽ khó căn chỉnh. Cần tinh chỉnh thông số phù hợp.
- **Đồng bộ dữ liệu**: Đảm bảo 5 embedding được lưu đầy đủ và gán đúng Employee ID trong FAISS.

## 5. Chiến lược kiểm thử
- **Unit Test**: Kiểm tra logic của `FaceGuide` với các tọa độ bbox giả lập.
- **UI Test**: Kiểm tra hiển thị khung guide trên các độ phân giải camera khác nhau (640x480, 1280x720).
- **Integration Test**: 
    - Thử nghiệm đăng ký 5 góc mặt và kiểm tra xem FAISS có nhận diện được từ các góc nghiêng hay không.
    - Kiểm tra liveness vẫn hoạt động tốt trong quy trình mới.
- **Performance Test**: So sánh FPS của stream khi có và không có overlay Face Guide.

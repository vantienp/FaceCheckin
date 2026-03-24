# Plan: Backend Refactor, Optimization & Admin Panel (Phase 7 Expansion)

## 1. Mục tiêu
Thực hiện các cải tiến dựa trên báo cáo Code Review (Phase 8), tối ưu hóa hiệu năng đồng thời (Concurrency), chuẩn hóa xử lý lỗi và bổ sung tính năng quản trị (Admin Panel/Settings) trên Frontend.

## 2. Các nội dung chính

### Task 1: Dọn dẹp mã nguồn (Cleanup)
- **Hành động:** Xóa thư mục `app/integration/` và file `is_api_client.py` do hệ thống hiện tại đóng vai trò là AI Service thuần túy, không gọi ngược về IS.
- **Rủi ro:** Không có.

### Task 2: Chuẩn hóa Types & Enums (Issue 5)
- **Tập tin thay đổi:** `app/core/types.py`
- **Nội dung:** 
    - Định nghĩa `CheckinStatus(str, Enum)`: `SUCCESS`, `FAILED`, `SPAM`, `UNRECOGNIZED`.
    - Định nghĩa `EnrollmentStatus(str, Enum)`: `SUCCESS`, `FAILED`.
- **Lợi ích:** Tránh lỗi typo "Magic Strings" và giúp code tường minh hơn.

### Task 3: Refactor Service Layer với Pydantic Models (Issue 2)
- **Tập tin thay đổi:** `app/services/checkin_service.py`, `app/services/enrollment_service.py`, `app/api/schemas.py`
- **Nội dung:**
    - Cập nhật các hàm trong Service trả về Pydantic models thay vì `Dict`.
    - Đảm bảo tính nhất quán giữa Service và API Endpoint.
- **Chiến lược test:** Chạy lại các test case hiện tại để đảm bảo kết quả API không đổi.

### Task 4: Tối ưu hóa Hiệu năng & Xử lý Đồng thời (Issue 3)
- **Tập tin thay đổi:** `app/api/deps.py`, `app/core/onnx_model.py`, `app/api/v1/endpoints/checkin.py`
- **Nội dung:**
    - Khởi tạo `asyncio.Semaphore(2)` trong `deps.py` để giới hạn tối đa 2 pipeline chạy cùng lúc (tránh nghẽn CPU/RAM).
    - Cấu hình ONNXRuntime: `intra_op_num_threads=2`, `inter_op_num_threads=1` trong `onnx_model.py`.
    - Sử dụng `run_in_threadpool` cho các tác vụ CPU-bound trong endpoint.
- **Rủi ro:** Cấu hình sai thread có thể làm giảm throughput nếu VM có nhiều core hơn. Cần monitor CPU.

### Task 5: Hệ thống Xử lý Lỗi Toàn cục (Issue 4)
- **Tập tin tạo mới:** `app/core/exceptions.py`
- **Tập tin thay đổi:** `app/main.py`
- **Nội dung:**
    - Tạo các custom exception: `AIBackendException`, `FaceDetectionError`, `LivenessFailedException`, `UserNotFoundError`.
    - Đăng ký `exception_handler` trong `main.py` để trả về JSON payload chuẩn hóa.

### Task 6: Sửa lỗi UI & Bổ sung Tab Quản trị (Admin Panel)
- **Backend:**
    - Bổ sung endpoint `GET /api/v1/admin/employees` (Liệt kê nhân viên).
    - Bổ sung endpoint `DELETE /api/v1/admin/employees/{id}` (Xóa nhân viên khỏi SQLite & FAISS).
    - Bổ sung endpoint `GET /api/v1/admin/logs` (Lấy lịch sử điểm danh đầy đủ).
- **Frontend:**
    - Sửa lỗi `NaN%` tại `ResultPanel.tsx` (đảm bảo mapping đúng trường `score`).
    - Tạo `frontend/src/components/SettingsView.tsx` để quản lý User và xem Log.
    - Cập nhật `App.tsx` để chuyển đổi giữa Dashboard và Settings.

## 3. Chiến lược Testing
1. **Unit Test:** Kiểm tra các Enums và Exception handlers.
2. **Integration Test:** Sử dụng `TestClient` để gọi các API mới (Admin) và kiểm tra Concurrency bằng cách gửi nhiều request đồng thời.
3. **UI Test:** Kiểm tra việc xóa user có đồng bộ giữa DB và Vector DB không. Kiểm tra hiển thị log history trên UI.

## 4. Các file cần chỉnh sửa
- `app/core/types.py`
- `app/core/onnx_model.py`
- `app/core/exceptions.py` (New)
- `app/api/deps.py`
- `app/api/schemas.py`
- `app/api/v1/api_router.py`
- `app/api/v1/endpoints/checkin.py`
- `app/api/v1/endpoints/enrollment.py`
- `app/api/v1/endpoints/admin.py` (New)
- `app/services/checkin_service.py`
- `app/services/enrollment_service.py`
- `app/storage/employee_repo.py`
- `app/storage/checkin_repo.py`
- `app/main.py`
- `frontend/src/App.tsx`
- `frontend/src/components/ResultPanel.tsx`
- `frontend/src/components/SettingsView.tsx` (New)
- `frontend/src/services/api.ts`

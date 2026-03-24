# Kế hoạch Hoàn thiện Hệ thống Quản trị & Giám sát (Admin & Monitoring Phase)

**Người thực hiện:** Senior AI Engineer (Gemini CLI)
**Ngày:** 2026-03-24
**Trạng thái:** Kế hoạch thực thi (Implementation Plan)

---

## 1. Mục tiêu
Nâng cấp AI Service từ một skeleton API thành một hệ thống **Production-ready** hoàn chỉnh, cung cấp đầy đủ các công cụ quản lý nhân sự, lịch sử (logs), giám sát sức khỏe hệ thống (health) và điều chỉnh cấu hình (config) thời gian thực.

## 2. Các nội dung chính

### Task 1: Nâng cấp Cơ sở dữ liệu (Database Migration)
- **Tập tin thay đổi:** `app/storage/sqlite_db.py`, `app/storage/checkin_repo.py`
- **Hành động:** 
    - Bổ sung các cột vào bảng `checkin_logs`: `type` (TEXT), `liveness_score` (REAL), `reason` (TEXT).
    - Cập nhật hàm `_create_tables` trong `sqlite_db.py` để hỗ trợ schema mới.
    - Viết script migration nhỏ (nếu cần) hoặc tự động `ALTER TABLE` nếu cột chưa tồn tại.
- **Mục tiêu:** Lưu trữ đủ dữ liệu phục vụ debug và thống kê.

### Task 2: Hoàn thiện API Logs (Observability)
- **Tập tin thay đổi:** `app/api/v1/endpoints/admin.py`, `app/storage/checkin_repo.py`, `app/api/schemas.py`
- **Nội dung:**
    - Cập nhật `LogSchema` để bao gồm các trường mới.
    - Cập nhật API `GET /api/v1/admin/logs`: Thêm các query parameters (`type`, `employee_id`, `from_date`, `to_date`).
    - Cập nhật `CheckinRepository.list_logs` để thực hiện query động theo filter.
- **Mục tiêu:** HR/Dev có thể tra cứu chính xác nguyên nhân thất bại của các lần check-in.

### Task 3: Quản lý Nhân sự Nâng cao (User CRUD)
- **Tập tin thay đổi:** `app/api/v1/endpoints/admin.py`, `app/storage/employee_repo.py`
- **Nội dung:**
    - Bổ sung `PUT /api/v1/admin/employees/{id}`: Cho phép cập nhật `name`, `department`.
    - Bổ sung `POST /api/v1/admin/employees/{id}/reenroll`: Xóa vector cũ trong FAISS và cho phép ghi đè bằng ảnh mới (vẫn sử dụng batch 5 ảnh).
- **Mục tiêu:** Linh hoạt trong việc thay đổi thông tin nhân viên mà không cần xóa đi tạo mới hoàn toàn.

### Task 4: API Cấu hình & Giám sát (System API)
- **Tập tin tạo mới:** `app/api/v1/endpoints/system.py`
- **Tập tin thay đổi:** `app/api/v1/api_router.py`, `app/core/config.py`
- **Nội dung:**
    - `GET /api/v1/system/config`: Trả về các tham số ngưỡng (thresholds) hiện tại.
    - `PUT /api/v1/system/config`: Cập nhật cấu hình trong bộ nhớ (realtime) và lưu lại vào `config.yaml`.
    - `GET /api/v1/system/health`: Kiểm tra trạng thái camera (nếu có connection), model load status, FAISS index status, RAM/CPU usage.
    - `GET /api/v1/system/stats`: Thống kê tổng số check-in, tỷ lệ thành công/thất bại theo ngày.
- **Mục tiêu:** Monitor hệ thống và tinh chỉnh tham số mà không cần restart service.

### Task 5: Bảo mật & Documentation
- **Tập tin thay đổi:** `app/main.py`, `app/api/deps.py`
- **Nội dung:**
    - Định nghĩa cơ chế xác thực đơn giản (API Key/Token) cho các endpoint `/admin/*` và `/system/*`.
    - (Documentation Only) Định nghĩa cấu trúc lưu trữ ảnh debug/enrollment (ví dụ: `data/images/{employee_id}/{timestamp}.jpg`). Lưu ý: Không thực hiện code lưu ảnh cho Task này theo yêu cầu.
- **Mục tiêu:** Đảm bảo an toàn cho các tác vụ quản trị.

---

## 3. Lịch trình & Task List (Todo Update)

Cập nhật vào `tasks/todo.md` - Phase 7.7:

- [ ] Task 7.7.1: Migrate SQLite schema (Thêm `type`, `reason`, `liveness_score`).
- [ ] Task 7.7.2: Refactor `CheckinRepository` & `LogSchema` để hỗ trợ dữ liệu mở rộng.
- [ ] Task 7.7.3: Hoàn thiện API Admin (Update User, Re-enroll, Advanced Logs Filter).
- [ ] Task 7.7.4: Triển khai API System (Config, Health, Stats).
- [ ] Task 7.7.5: Phát triển UI Admin/Settings trên Frontend để tương tác với các API mới.
- [ ] Task 7.7.6: Tích hợp API Key/Token bảo mật cho luồng quản trị.

---

## 4. Rủi ro & Giải pháp
- **Xung đột FAISS khi Re-enroll**: Nếu xóa không sạch index cũ, search sẽ ra 2 kết quả. Giải pháp: Sử dụng `matcher.delete_employee(id)` triệt để trước khi add mới.
- **Lưu cấu hình**: Việc lưu lại file `config.yaml` sau khi `PUT /config` cần đảm bảo không làm mất các comment hoặc định dạng ban đầu. Giải pháp: Sử dụng `ruamel.yaml` để bảo toàn định dạng file YAML.

---

*Tài liệu này là căn cứ để triển khai các bước tiếp theo trong Phase 7.*

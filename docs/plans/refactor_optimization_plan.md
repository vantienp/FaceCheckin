# Plan: System Optimization & Refactoring

## 1. Background & Motivation
Dựa trên kết quả Code Review và yêu cầu từ `tasks/request.md`, hệ thống cần được tối ưu hóa về hiệu năng I/O (FAISS), tính toàn vẹn dữ liệu (SQLite FK), và chuẩn hóa các nợ kỹ thuật (Concurrency, Magic Numbers, Upsert Logic).

## 2. Proposed Solutions

### A. High: FAISS Disk I/O Optimization
- **Vấn đề:** Ghi đĩa FAISS quá nhiều lần trong quá trình enrollment.
- **Giải pháp:** 
    - Chỉnh sửa `Matcher.add_employee` để nhận tham số `save: bool = True`.
    - Cập nhật `EnrollmentService.enroll` để gọi `add_employee(save=False)` cho 4 ảnh đầu và `save=True` cho ảnh cuối cùng (hoặc gọi `db.save()` thủ công sau vòng lặp).
    - Thêm phương thức `Matcher.bulk_add_embeddings` để tối ưu hơn.

### B. Medium: FAISS Delete Logic
- **Vấn đề:** `reconstruct` có thể không hiệu quả hoặc không khả dụng trên một số loại index.
- **Giải pháp:** 
    - Để đảm bảo tính bền vững, ta nên lưu trữ "Source of Truth" cho embeddings trong một bảng SQLite (`employee_embeddings`).
    - Khi xóa nhân viên, ta xóa trong SQLite và rebuild FAISS index từ các embeddings còn lại trong SQLite. 
    - Điều này giải quyết triệt để vấn đề `reconstruct` và rủi ro mất đồng bộ giữa index và mapping file.

### C. Medium: Foreign Key Constraints
- **Vấn đề:** Lưu `employee_id="UNKNOWN"` vi phạm ràng buộc FK đến bảng `employees`.
- **Giải pháp:** 
    - Chỉnh sửa Schema SQLite: Cho phép `checkin_logs.employee_id` nhận giá trị `NULL`.
    - Khi không nhận diện được face, lưu `NULL` thay vì `"UNKNOWN"`. Đây là cách xử lý chuẩn tắc trong RDBMS.
    - Kích hoạt `PRAGMA foreign_keys = ON` trong `SQLiteDB`.

### D. Concurrency & Performance (4 vCPU Optimization)
- **Vấn đề:** Sự không nhất quán giữa `run_in_threadpool` và `asyncio.to_thread`.
- **Phân tích:** Cả hai đều sử dụng thread pool để tránh block event loop. Với 4 vCPU, việc sử dụng `Semaphore(2)` là hoàn toàn hợp lý để tránh tranh chấp tài nguyên AI (Inference).
- **Giải pháp:** Thống nhất sử dụng `asyncio.to_thread` (Python 3.9+) vì nó tường minh và là standard hiện đại. Giữ nguyên `Semaphore(2)`.

### E. Technical Debt & Cleanup
- **Upsert Logic:** Triển khai `EmployeeRepository.upsert` sử dụng cú pháp `INSERT INTO ... ON CONFLICT(employee_id) DO UPDATE`.
- **DateTime:** Chuyển `datetime.utcnow()` sang `datetime.now(timezone.utc)`.
- **Magic Numbers:** Di chuyển tất cả các threshold (0.7, 0.75, v.v.) vào `app/core/config.py` và `config.yaml`.

## 3. Implementation Steps

### Phase 1: Storage & Repository Refactoring
1.  Cập nhật `SQLiteDB` để bật FK và migrate `employee_id` sang nullable.
2.  Tạo bảng `employee_embeddings` trong SQLite để lưu trữ raw embeddings.
3.  Triển khai `upsert` trong `EmployeeRepository`.

### Phase 2: FAISS & Matcher Optimization
1.  Chỉnh sửa `FaissDB` để hỗ trợ rebuild từ SQLite.
2.  Chỉnh sửa `Matcher` để tối ưu việc thêm/xóa hàng loạt.

### Phase 3: Service Layer Refactoring
1.  Cập nhật `EnrollmentService` để sử dụng logic `upsert` và lưu embedding vào DB.
2.  Cập nhật `CheckinService` để xử lý log với `employee_id=None`.
3.  Cập nhật `AntiSpamService` với `timezone-aware datetime`.

### Phase 4: API & Config Standardization
1.  Thống nhất `asyncio.to_thread` trong tất cả các endpoints.
2.  Đưa toàn bộ magic numbers vào `Settings`.

## 4. Verification & Testing
- **Unit Tests:** Kiểm tra logic `upsert` và `rebuild index`.
- **Integration Tests:** Chạy thử Enrollment 5 ảnh và xác nhận chỉ có 1 lần ghi đĩa FAISS.
- **Integrity Test:** Xóa nhân viên và kiểm tra FAISS index vẫn hoạt động chính xác.
- **Concurrency Test:** Gửi đồng thời 4 request check-in để xác nhận Semaphore hoạt động.

## 5. Potential Risks
- **Migration Risk:** Việc đổi `employee_id` sang nullable trên SQLite có thể cần tạo bảng tạm nếu SQLite phiên bản cũ không hỗ trợ `ALTER COLUMN`.
- **Performance Risk:** Rebuild FAISS index từ SQLite sẽ chậm hơn `reconstruct` nếu số lượng nhân viên cực lớn (nhưng với hệ thống check-in nội bộ < 1000 người thì không ảnh hưởng).

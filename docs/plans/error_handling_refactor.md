# Plan: Error & Exception Handling Refactor

## 1. Background & Motivation
Hiện tại việc xử lý lỗi trong hệ thống đang bị phân tán:
- Repository nuốt lỗi và trả về `False`.
- Service trả về object response chứa trạng thái `FAILED` thay vì ném exception.
- Thiếu các custom exception cho các lỗi hệ thống (I/O, Model, Image).
- Global Exception Handler đã có nhưng chưa được tận dụng tối đa.

## 2. Proposed Solutions

### A. Core Exceptions Expansion (`app/core/exceptions.py`)
Thêm các class exception mới kế thừa từ `AIBackendException`:
- `StorageError`: Lỗi liên quan đến SQLite hoặc FAISS I/O.
- `ModelLoadError`: Lỗi khi không nạp được model ONNX.
- `ImageProcessError`: Lỗi khi decode base64 hoặc xử lý ảnh lỗi.
- `ValidationError`: Lỗi dữ liệu đầu vào không hợp lệ (ngoài Pydantic validation).

### B. Repository Layer Refactoring
- Loại bỏ `try-except` trả về `False` trong các repo.
- Cho phép exception nổi lên trên hoặc wrap lại thành `StorageError`.
- Điều này giúp Service Layer biết chính xác *tại sao* thao tác thất bại.

### C. Service Layer Refactoring
- Chuyển từ việc trả về response object chứa lỗi sang việc **ném exception**.
- Ví dụ: `EnrollmentService.enroll` sẽ ném `AIBackendException` hoặc con của nó nếu thất bại.
- Service chỉ trả về data thành công hoặc ném lỗi.

### D. API Layer & Global Handler Standardization
- Cập nhật các endpoint để không cần check `if result.status == "FAILED"`.
- Global Exception Handler trong `main.py` sẽ chịu trách nhiệm định dạng JSON response dựa trên exception ném ra.
- Đảm bảo log đầy đủ stack trace cho các lỗi 500 nhưng trả về message thân thiện cho 200/400.

## 3. Implementation Steps

### Phase 1: Core & Infrastructure
1. Cập nhật `app/core/exceptions.py`.
2. Cập nhật `OnnxModel` để ném `ModelLoadError` thay vì `FileNotFoundError` chung chung.

### Phase 2: Repository & Service
1. Refactor `EmployeeRepository` và `CheckinRepository`.
2. Refactor `EnrollmentService` và `CheckinService`.
3. Cập nhật `AntiSpamService` để ném `AntiSpamException`.

### Phase 3: API & Main
1. Cập nhật `app/api/v1/endpoints/*.py` để tinh gọn logic.
2. Cập nhật `app/main.py` exception handlers.

## 4. Verification & Testing
- Unit test: Đảm bảo các repo ném exception khi DB bị lock hoặc lỗi query.
- Integration test: Gọi API với ảnh rác, ID rác và xác nhận trả về JSON error đúng format.

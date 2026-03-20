# Kế hoạch Triển khai Phase 5: Hệ thống luồng nhận URL ảnh (System Flow with FE, BE)

## 1. Mục tiêu
Thay đổi cơ chế nhận dữ liệu đầu vào của hệ thống AI Backend (AI-BE) từ việc gửi ảnh trực tiếp (Base64) sang việc nhận URL (từ Azure Blob Storage hoặc các dịch vụ lưu trữ khác). Điều này giúp giảm kích thước request body, tận dụng hạ tầng CDN/Storage và cho phép FE/BE của công ty quản lý việc lưu trữ ảnh.

## 2. Phân tích hiện trạng (Sau Phase 4)
- Các endpoint `/api/v1/checkin/process` và `/api/v1/enroll/batch` hiện đang nhận `image_base64`.
- Quá trình giải mã ảnh đang sử dụng `cv2.imdecode` trên RAM sau khi decode Base64.
- Hệ thống đã sẵn sàng cho Dependency Injection và Pydantic Schemas.

## 3. Kế hoạch triển khai chi tiết

### Phase 5.1: Cập nhật Data Schemas (Pydantic)
- **Tập tin thay đổi:** `app/api/schemas.py`
- **Nội dung:** 
    - Bổ sung trường `image_url: Optional[str]` vào `CheckinRequest`.
    - Bổ sung trường `image_urls: Optional[List[str]]` vào `EnrollmentBatchRequest`.
    - Đảm bảo ít nhất một trong hai (Base64 hoặc URL) được cung cấp thông qua `root_validator`.

### Phase 5.2: Xây dựng Module Network & Tiện ích tải ảnh Async
- **Tập tin tạo mới:** `app/utils/network_ops.py`
- **Nội dung:**
    - Sử dụng `httpx.AsyncClient` để tải ảnh không đồng bộ.
    - Triển khai hàm `download_image_async(url: str) -> np.ndarray`:
        - Tải byte array từ URL.
        - Sử dụng `np.frombuffer` kết hợp `cv2.imdecode` để chuyển trực tiếp từ byte array sang ma trận ảnh (BGR) trên RAM mà không lưu file tạm.
        - Tối ưu hóa: Sử dụng `httpx` với pool connection để tái sử dụng kết nối.

### Phase 5.3: Refactor API Endpoints sang Async
- **Tập tin thay đổi:** `app/api/v1/endpoints/checkin.py`, `app/api/v1/endpoints/enrollment.py`
- **Nội dung:**
    - Chuyển logic giải mã ảnh sang xử lý cả hai trường hợp: URL và Base64.
    - Sử dụng `await download_image_async(url)` để không block event loop trong khi chờ tải ảnh.
    - Xử lý lỗi network (timeout, 404, invalid image format).

### Phase 5.4: Quản lý HTTP Client qua Dependency Injection
- **Tập tin thay đổi:** `app/api/deps.py`
- **Nội dung:**
    - Khởi tạo một `httpx.AsyncClient` toàn cục (singleton) và cung cấp thông qua FastAPI Dependency để tối ưu hiệu năng connection pool.

### Phase 5.5: Cấu hình và Tối ưu hóa cho 4 vCPU
- **Tập tin thay đổi:** `app/core/config.py`, `app/main.py`
- **Nội dung:**
    - Cấu hình `num_threads` cho ONNXRuntime và OpenCV phù hợp với 4 vCPU (thường set `num_threads=2` hoặc `4`).
    - Giới hạn số lượng request xử lý song song nếu cần thiết để tránh quá tải CPU (CPU Throttling).

## 4. Các file dự kiến sẽ chỉnh sửa/tạo mới
- `app/api/schemas.py` (Chỉnh sửa)
- `app/api/deps.py` (Chỉnh sửa)
- `app/api/v1/endpoints/checkin.py` (Chỉnh sửa)
- `app/api/v1/endpoints/enrollment.py` (Chỉnh sửa)
- `app/utils/network_ops.py` (Tạo mới)
- `app/core/config.py` (Chỉnh sửa - thêm timeout config cho download)

## 5. Phân tích Rủi ro và Biện pháp giảm thiểu

### Rủi ro 1: Latency do tải ảnh từ URL
- **Vấn đề:** Thời gian tải ảnh từ Azure Blob có thể biến động tùy vào region và băng thông.
- **Giảm thiểu:** Thiết lập timeout chặt chẽ (ví dụ 3-5s). Sử dụng `httpx` async để AI-BE vẫn có thể tiếp nhận request khác trong lúc chờ.

### Rủi ro 2: Bảo mật URL
- **Vấn đề:** URL ảnh có thể cần chữ ký (SAS Token) hoặc Header Authorization.
- **Giảm thiểu:** AI-BE sẽ nhận URL đầy đủ (đã bao gồm SAS token) từ FE gửi lên. Hỗ trợ truyền headers nếu cần thiết.

### Rủi rồ 3: Tràn RAM do nhiều request song song tải ảnh
- **Vấn đề:** 4 vCPU thường đi kèm với lượng RAM giới hạn (~4-8GB). Tải nhiều ảnh lớn cùng lúc có thể gây OOM.
- **Giảm thiểu:** Kiểm tra kích thước file (`Content-Length`) trước khi tải toàn bộ byte array.

## 6. Chiến lược Testing
- **Unit Test:** Mock `httpx.AsyncClient` để test logic download và decode mà không cần network thật.
- **Integration Test:** Tạo API test truyền URL thật (ví dụ ảnh public trên GitHub hoặc Azure) và kiểm tra kết quả nhận diện.
- **Performance Test:** Sử dụng `locust` hoặc `wrk` để test đồng thời 10-20 request check-in xem 4 vCPU có bị treo không.

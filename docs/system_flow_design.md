Idea như sau:

### 1\. Tối ưu phía FE (React)

Tuyệt đối không gửi ảnh gốc dung lượng vài MB từ camera lên server. Phía Client phải chịu trách nhiệm làm nhẹ payload.

- **Resize & Compress tại Client (Bắt buộc):** Sử dụng các thư viện như `react-native-image-resizer` (cho Mobile) hoặc `browser-image-compression` (cho Web) để ép cứng độ phân giải về tối đa 720p (1280x720). Đặt mức độ nén (quality) khoảng 80% với định dạng JPEG hoặc WebP. Việc này giúp giảm dung lượng ảnh từ 2-3MB xuống chỉ còn 50-150KB/ảnh mà AI vẫn nhìn rõ.

- **FE** gọi API lên hệ thống (có thể là .NET BE) xin 5 cái **Presigned URL** của Cloud Storage (Azure Blob Storage). **FE** đẩy thẳng 5 ảnh lên Azure Blob thông qua các URL này. Quá trình này không đi qua FastAPI nên API không bị nghẽn. Khi đẩy xong, **FE** gửi 5 cái link Blob URL đó cho FastAPI.

- **Chiến lược Upload ngầm (Tùy chọn):** Thay vì người dùng chụp xong 5 tấm ảnh rồi ấn "Gửi" mới bắt đầu đẩy 1 cục data lên chờ đợi, có thể upload ngầm từng ảnh ngay khi chụp. Tuy nhiên, hướng đến việc tự động check-in nên sẽ không có bất kỳ button nào mà tự động chụp. Hướng đến việc tương lại khi phía BE ổn định sẽ tách ra và cho FE chạy một flow face detect với model scrfd để tự động detect và chụp khuôn mặt nhằm tăng trải nghiệm người dùng.

### 2\. Tối ưu phía API Server (FastAPI)

FastAPI sinh ra để xử lý các tác vụ bất đồng bộ cực tốt, bạn cần tận dụng triệt để tính năng này.

- **FastAPI** nằm cùng mạng nội bộ (internal network) của Azure với Blob Storage, nó sẽ kéo ảnh về với tốc độ Gigabit cực nhanh và ném vào CPU xử lý.

- **Sử dụng `UploadFile` (Streaming I/O):** Định nghĩa endpoint nhận file là `files: list[UploadFile] = File(...)`. Ưu điểm của `UploadFile` là nó dùng `SpooledTemporaryFile` --- những file nhỏ sẽ nằm trên RAM, còn file lớn sẽ được ghi mượt mà ra ổ cứng dưới dạng stream, giúp server không bị tràn RAM khi 50 người cùng ném 250 ảnh lên.

- **Hàm `async def` và Không lưu file ra đĩa:** Đảm bảo endpoint của bạn là `async def`. Khi đọc ảnh, đừng dùng `cv2.imread()` từ ổ cứng. Hãy đọc thẳng byte array từ bộ nhớ bằng `await file.read()`, sau đó dùng `numpy.frombuffer` và `cv2.imdecode()` để chuyển thành ma trận ảnh trên RAM, rồi đẩy thẳng vào module AI.

- **Cấu hình Uvicorn/Gunicorn:** Chạy FastAPI bằng Gunicorn kết hợp Uvicorn workers. Ví dụ: `gunicorn -w 4 -k uvicorn.workers.UvicornWorker`. Số lượng worker thường bằng số lượng CPU core (ở đây bạn có 12 vCPUs, có thể set từ 4 đến 8 workers để handle kết nối mạng, chừa tài nguyên cho module AI).

### 3\. Giải pháp nâng cao: Direct Upload (Khuyên dùng nếu mạng chập chờn)

Nếu băng thông mạng từ phía người dùng đến server AI bị hạn chế, bạn nên tách việc "upload file" và "xử lý AI" ra.

1.  **FE** gọi API lên hệ thống (có thể là .NET BE) xin 5 cái **Presigned URL** của Cloud Storage (Azure Blob Storage).

2.  **FE** đẩy thẳng 5 ảnh lên Azure Blob thông qua các URL này. Quá trình này không đi qua FastAPI nên API không bị nghẽn.

3.  Khi đẩy xong, **FE** gửi 5 cái link Blob URL đó cho FastAPI.

4.  **FastAPI** nằm cùng mạng nội bộ (internal network) của Azure với Blob Storage, nó sẽ kéo ảnh về với tốc độ Gigabit cực nhanh và ném vào GPU xử lý.

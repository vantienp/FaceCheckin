# Code Review Report - Internal Face Checkin System

## 1. Tổng quan hệ thống (System Overview)

Hệ thống là một ứng dụng điểm danh nội bộ sử dụng nhận diện khuôn mặt, được xây dựng trên nền tảng FastAPI. Kiến trúc tập trung vào xử lý Pipeline AI (Detection -> Alignment -> Liveness -> Embedding) và So khớp vector (FAISS). Hệ thống cung cấp các API endpoint thông qua HTTP REST phục vụ cho frontend và chuẩn bị sẵn sàng cho việc tích hợp với Hệ thống Nội bộ (Internal System - IS).

## 2. Cấu trúc thư mục (Repository Organization)

Dự án được tổ chức theo mô hình Layered Architecture:

- `app/api/`: Định nghĩa API Router, Schema, và Dependency Injection (`deps.py`).
- `app/services/`: Logic nghiệp vụ lõi (`checkin_service.py`, `enrollment_service.py`, `anti_spam.py`).
- `app/pipeline/`: Lớp điều phối (Orchestrator) kết nối các mô hình AI riêng lẻ (`face_pipeline.py`).
- `app/vision/` & `app/ai/`: Lớp xử lý AI/Computer Vision thấp hơn (Detector, Aligner, Embedder, Liveness).
- `app/recognition/`: Quản lý CSDL Vector FAISS và Matcher.
- `app/storage/`: Tương tác với CSDL Relational SQLite.
- `app/integration/`: Nơi chứa code giao tiếp với external services (`is_api_client.py` hiện tại đang trống).

## 3. Luồng hoạt động (System Flow)

1. **Request Lifecycle**: Client gọi API REST tới endpoint `/api/v1/checkin` hoặc `/api/v1/enroll`.
2. **Dependency Injection**: FastAPI sử dụng `app.api.deps` để inject `CheckinService` (hoặc `EnrollmentService`). Các AI Model (Pipeline, FAISS) được khởi tạo dưới dạng Singleton để tiết kiệm bộ nhớ và thời gian load mô hình.
3. **Pipeline Processing**: `CheckinService` gọi `FacePipeline.process()`. Pipeline sẽ chạy tuần tự:
   - `SCRFDDetector`: Phát hiện Face (hoặc dùng pre-detected faces).
   - `FaceAligner`: Căn chỉnh khuôn mặt.
   - `LivenessCheck`: Đánh giá ảnh thật/giả.
   - `FaceEmbedder`: Trích xuất vector 512-d.
4. **Business Rule Evaluation**: `CheckinService` kiểm tra ngưỡng liveness (từ `settings.liveness.threshold`). Nếu qua, tiến hành so khớp với `Matcher` (FAISS).
5. **Anti-Spam & Storage**: Nếu nhận diện thành công, hệ thống qua lớp Anti-spam để chống spam request, sau đó lưu kết quả vào SQLite qua `CheckinRepository`.
6. **Integration (Pending)**: Luồng gửi dữ liệu điểm danh sang IS chưa được implement (file `app/integration/is_api_client.py` đang rỗng).

## 4. Các Entry Points (Entry Points)

- **API Server**: `app/main.py` - Chạy Uvicorn server, cấu hình CORS (cho Vite localhost:5173 và 3000) và gắn router `/api/v1`.
- **API Routers**: `app/api/v1/api_router.py` quản lý các prefix `/checkin` và `/enroll`.
- **Health Check**: `GET /health` trong `main.py`.

## 5. Các lớp Service & Module (Service Layers & Modules)

- **Dependency Injection (`app/api/deps.py`)**: Đóng vai trò như một IoC container đơn giản. Khởi tạo Singleton cho các components nặng (`_db`, `_faiss_db`, `_pipeline`) và factory functions cho các Repositories/Services.
- **Service Layer (`app/services/`)**: Tách biệt rõ ràng với tầng HTTP và AI. `CheckinService` và `EnrollmentService` chỉ nhận np.ndarray và trả về dict kết quả.
- **Pipeline Layer (`app/pipeline/`)**: Đóng gói các thuật toán AI phức tạp. Dễ dàng mock/stub khi test Service Layer.

## 6. Hệ thống Utility (Utility Modules)

- `app/core/logger.py`: Cung cấp logger chuẩn hóa cho toàn dự án.
- `app/core/config.py`: Quản lý tham số cấu hình (vd: ngưỡng liveness, FAISS path).
- `app/core/types.py`: Định nghĩa các cấu trúc dữ liệu chung (`FaceResult`, `FaceBox`).

## 7. Đồ thị gọi hàm & Phụ thuộc (Function Call Graph & Dependencies)

```text
Client -> app.main (FastAPI) -> app.api.v1.endpoints.checkin
endpoints.checkin -> app.api.deps.get_checkin_service()
app.api.deps -> Khởi tạo CheckinService (inject Singleton Pipeline, Repos)
CheckinService.process_frame() -> FacePipeline.process()
FacePipeline.process() -> SCRFDDetector, FaceAligner, LivenessCheck, FaceEmbedder
CheckinService.process_frame() -> Matcher.match() -> FaissDB
CheckinService.process_frame() -> AntiSpamService.is_spam()
CheckinService.process_frame() -> CheckinRepository.log_checkin()
```

## 8. Các vấn đề tồn tại & Đề xuất Refactor (Issues & Refactoring Suggestions)

### 1. Kiến trúc Integration với IS (IS Integration Architecture)

- **Vấn đề**: File `app/integration/is_api_client.py` trống. Hiện tại chưa có luồng đẩy dữ liệu điểm danh về hệ thống IS.
- **Đề xuất**:
  - Triển khai `ISApiClient` để quản lý gọi HTTP request (sử dụng `httpx` async).
  - Tích hợp gọi IS vào `CheckinService` sau bước `CheckinRepository.log_checkin()`.
  - Thiết kế cơ chế Retry/DLQ (Dead Letter Queue) nếu hệ thống IS downtime, hoặc sử dụng Background Tasks của FastAPI để không block request trả về của Camera/Frontend.

-> Bỏ qua vấn đề này vì hiện tại dự án đang được cấu hình như là một backend service xử lý AI vì vậy không cần gọi ngược -> đề xuất xoá cả folder và file `app/integration/is_api_client.py`

### 2. Quản lý Request/Response Schema

- **Vấn đề**: `CheckinService` trả về kiểu `Dict` (`{"status": "SUCCESS", ...}`) thay vì sử dụng Pydantic Models. Điều này dễ dẫn đến lỗi khi tích hợp với Endpoint và API Documentation.
- **Đề xuất**: Sử dụng Pydantic models (từ `app/api/schemas.py`) ngay trong tầng Service (ví dụ: `CheckinResult`, `CheckinError`) để đảm bảo Type Safety và Swagger UI rõ ràng.

-> Tiến hành theo đề xuất.

### 3. Hiệu năng & Xử lý Đồng thời (Concurrency & Performance)

- **Vấn đề**: `FacePipeline.process` chứa các model ONNX nặng. Dù ONNXRuntime có tối ưu, nhưng nếu nhiều Camera gửi request cùng lúc tới API `/checkin`, có thể gây nghẽn (Blocking IO/CPU bound).
- **Đề xuất**:
  - Nếu số lượng camera lớn, cần đưa `FacePipeline` vào ProcessPoolExecutor hoặc tách ra một worker service (ví dụ: Celery/Redis Queue) để không block Event Loop của FastAPI.
  - Tạm thời với quy mô nhỏ: Đảm bảo sử dụng `run_in_threadpool` (hoặc cấu hình FastApi worker) để xử lý CPU-bound tasks.

-> Xử lý theo hướng sau:

## SPEC: Optimize Concurrency for FacePipeline

#### 1\. Mục tiêu

- Tránh block FastAPI event loop

- Giới hạn số lượng pipeline chạy đồng thời

- Tối ưu cho VM 4vCPU

---

#### 2\. Implementation

##### (1) Wrap pipeline bằng threadpool

```python
from fastapi.concurrency import run_in_threadpool

async def run_pipeline(image):
    return await run_in_threadpool(pipeline.process, image)
```

---

##### (2) Thêm semaphore global

```python
import asyncio

PIPELINE_CONCURRENCY = 2
semaphore = asyncio.Semaphore(PIPELINE_CONCURRENCY)
```

---

##### (3) Apply vào endpoint/service

```python
async def process_frame(image):
    async with semaphore:
        result = await run_in_threadpool(pipeline.process, image)
    return result
```

---

##### (4) Uvicorn config

```python
uvicorn app.main:app --workers 2
```

---

#### 3\. ONNX Runtime config (nếu có)

```python
session_options.intra_op_num_threads = 2
session_options.inter_op_num_threads = 1
```

---

#### 4\. Expected outcome

- API không bị block

- CPU usage ổn định

- Hệ thống chịu được nhiều camera hơn

### 4. Xử lý Lỗi & Exception (Error Handling)

- **Vấn đề**: Không thấy cơ chế Global Exception Handler trong `main.py`. Nếu AI Pipeline crash (ví dụ Out of Memory), API sẽ trả về lỗi 500 không thân thiện.
- **Đề xuất**: Thêm custom Exception classes (`FaceDetectionError`, `LivenessFailedException`) và bắt chúng tại tầng API hoặc Global Exception Handler để chuẩn hóa error payload JSON.

-> Tiến hành theo đề xuất.

### 5. Magic Strings

- **Vấn đề**: Các string trạng thái `"SUCCESS"`, `"FAILED"`, `"SPAM"`, `"UNRECOGNIZED"` đang hardcode.
- **Đề xuất**: Định nghĩa `enum.Enum` (ví dụ: `CheckinStatus`) trong `app/core/types.py` để dùng chung.

-> Tiến hành theo đề xuất.

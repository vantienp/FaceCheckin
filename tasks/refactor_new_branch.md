# Refactor Documentation - AI Backend Optimization

Tài liệu này ghi lại các thay đổi quan trọng trong cấu trúc hệ thống nhằm tối ưu hóa hiệu suất, bảo mật và khả năng triển khai Docker.

## 1. Dependency Management

- **File:** `requirements.txt`
- **Thay đổi:** Chuyển `opencv-python` thành `opencv-python-headless`.
- **Lý do:** Giảm dung lượng image Docker và tránh các lỗi thiếu thư viện X11/GUI trên môi trường server.

## 2. Dockerfile Optimization

- **File:** `Dockerfile`
- **Thay đổi:**
  - Cấu trúc lại các layer để tận dụng cache (hệ thống lib -> pip install -> models -> code).
  - Sử dụng non-root user với UID:GID là 1001:appgroup để tăng cường bảo mật.
  - Loại bỏ các thư viện hệ thống dư thừa (libgl1-mesa-glx) vì đã dùng bản headless.
  - Thiết lập `PYTHONPATH="/app"` rõ ràng.

## 3. Nâng cấp Logic Khởi động (Lifespan Management)

- **File:** `app/main.py`
- **Thay đổi:**
  - Khởi tạo tập trung các thành phần AI (`FacePipeline`, `Matcher`, `EmployeeRepository`) ngay trong hàm `lifespan`.
  - **Model Warm-up:** Thực hiện một lượt inference giả lập với ảnh `np.zeros` để khởi tạo engine của ONNX Runtime.
  - Lưu trữ các instance vào `app.state` thay vì sử dụng singleton toàn cục rải rác.
- **Lợi ích:** Đảm bảo request đầu tiên của người dùng không bị delay và quản lý vòng đời tài nguyên tốt hơn.

## 4. Cấu trúc lại Dependency Injection

- **File:** `app/api/deps.py`
- **Thay đổi:**
  - Các hàm `get_pipeline`, `get_matcher`, `get_employee_repo` hiện tại yêu cầu tham số `request: Request`.
  - Thay vì tự khởi tạo mới hoặc dùng singleton module-level, chúng truy xuất trực tiếp từ `request.app.state`.
- **Lưu ý cho Dev:** Khi sử dụng các dependency này trong router, FastAPI sẽ tự động inject `Request`.

## 5. Cấu hình Biến môi trường

- **File:** `app/core/config.py`
- **Xác nhận:** Hệ thống đã sử dụng Pydantic `BaseSettings` với `env_nested_delimiter="__"`.
- **Cách dùng:** Có thể ghi đè bất kỳ cấu hình nào qua biến môi trường, ví dụ: `MODELS__DETECTOR` để đổi đường dẫn model detector.

## 6. Sửa lỗi Dependency & Health Check Refactoring

- **File:** `app/api/deps.py`, `app/api/v1/endpoints/system.py`
- **Thay đổi:**
  - Thêm dependency `get_faiss_db` vào `app/api/deps.py` để truy xuất `FaissDB` từ `app.state.matcher.db`.
  - Cấu trúc lại endpoint `/health` trong `system.py` để sử dụng `Depends(get_faiss_db)` và `Depends(get_pipeline)` thay vì import và gọi thủ công trong hàm.
- **Lý do:** Khắc phục lỗi `ImportError` gây crash ứng dụng khi khởi động và đảm bảo tính nhất quán với mô hình Dependency Injection của toàn hệ thống.

- **mã nguồn đã thay đổi**:

`app/api/deps.py`

```
╭──────────────────────────────────────────────────────────────────────────────╮
│ ✓  Edit app\api\deps.py: import asyncio... => import asyncio...              │
│                                                                              │
│ 37   def get_checkin_repo() -> CheckinRepository:                            │
│ 38       return CheckinRepository(_db)                                       │
│ 39                                                                           │
│ 40 + def get_faiss_db(request: Request) -> FaissDB:                          │
│ 41 +     """Dependency to get FaissDB from app state via matcher."""         │
│ 42 +     return request.app.state.matcher.db                                 │
│ 43 +                                                                         │
│ 44   def get_matcher(request: Request) -> Matcher:                           │
│ 45       """Dependency to get Matcher from app state."""                     │
│ 46       return request.app.state.matcher                                    │
╰──────────────────────────────────────────────────────────────────────────────╯
```

`app/api/v1/endpoints/system.py`

```
╭──────────────────────────────────────────────────────────────────────────────╮
│ ✓  Edit app\api\v1\endpoints\system.py: from fastapi import APIRouter,... =… │
│                                                                              │
│ 12   START_TIME = time.time()                                                │
│ 13                                                                           │
│ 14   @router.get("/health")                                                  │
│ 15 - async def health_check():                                               │
│ 15 + async def health_check(                                                 │
│ 16 +     faiss_db = Depends(get_faiss_db),                                   │
│ 17 +     pipeline = Depends(get_pipeline)                                    │
│ 18 + ):                                                                      │
│ 19       """Monitor system health."""                                        │
│ 20       # Check FAISS                                                       │
│ 18 -     faiss_status = False                                                │
│ 19 -     try:                                                                │
│ 20 -         from app.api.deps import get_faiss_db                           │
│ 21 -         db = get_faiss_db()                                             │
│ 22 -         faiss_status = db.index.ntotal >= 0                             │
│ 23 -     except:                                                             │
│ 24 -         faiss_status = False                                            │
│ 21 +     faiss_status = faiss_db.index.ntotal >= 0                           │
│ 22                                                                           │
│ 23       # Check Pipeline/Models                                             │
│ 27 -     model_status = False                                                │
│ 28 -     try:                                                                │
│ 29 -         from app.api.deps import get_pipeline                           │
│ 30 -         pipeline = get_pipeline()                                       │
│ 31 -         model_status = pipeline.detector is not None                    │
│ 32 -     except:                                                             │
│ 33 -         model_status = False                                            │
│ 24 +     model_status = pipeline.detector is not None                        │
│ 25                                                                           │
│ 26       return {                                                            │
│ 27           "status": "healthy" if faiss_status and model_status else       │
│      "degraded",                                                             │
│ 30           "memory_usage": psutil.virtual_memory().percent,                │
│ 31           "models_loaded": model_status,                                  │
│ 32           "faiss_loaded": faiss_status,                                   │
│ ════════════════════════════════════════════════════════════════════════════ │
│ 42 -         "faiss_count": get_faiss_db().index.ntotal if faiss_status else │
│    0                                                                         │
│ 33 +         "faiss_count": faiss_db.index.ntotal if faiss_status else 0     │
│ 34       }                                                                   │
│ 35                                                                           │
│ 36   @router.get("/health/models")                                           │
╰──────────────────────────────────────────────────────────────────────────────╯
```

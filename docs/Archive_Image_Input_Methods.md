# Archive: Image Input Methods (URL & Multipart)

This document contains the source code and logic for handling image input via URLs and Multipart/form-data File Uploads, which were removed in Phase 7.6 to prioritize Base64.

## 1. Multipart/form-data (Direct File Upload)

### Endpoint: Check-in
```python
@router.post("/process-file", response_model=CheckinResponse)
async def process_checkin_file(
    file: UploadFile = File(...),
    service: CheckinService = Depends(get_checkin_service)
):
    """
    Process face check-in from a multipart uploaded file.
    """
    try:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return CheckinResponse(status="FAILED", reason="Invalid image file")
            
        result = service.process_frame(frame)
        return CheckinResponse(**result)
    except Exception as e:
        return CheckinResponse(status="FAILED", reason=f"Internal error: {str(e)}")
```

### Endpoint: Enrollment (Batch)
```python
@router.post("/batch-file", response_model=EnrollmentResponse)
async def enroll_batch_file(
    employee_id: str = Form(...),
    name: str = Form(...),
    department: Optional[str] = Form(None),
    files: List[UploadFile] = File(...),
    service: EnrollmentService = Depends(get_enrollment_service)
):
    if len(files) != 5:
        return EnrollmentResponse(status="FAILED", reason="Exactly 5 images required")

    embeddings = []
    for file in files:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        embedding = service.capture_pose(frame)
        embeddings.append(embedding)
        
    success = service.enroll(employee_id, name, embeddings, department)
    return EnrollmentResponse(status="SUCCESS" if success else "FAILED")
```

## 2. Image URL (Download from Network)

### Utility: `network_ops.py`
```python
import httpx
import cv2
import numpy as np
import asyncio

async def download_image_async(url: str, client: httpx.AsyncClient):
    try:
        response = await client.get(url)
        if response.status_code == 200:
            arr = np.frombuffer(response.content, np.uint8)
            return cv2.imdecode(arr, cv2.IMREAD_COLOR)
    except Exception:
        return None
```

### Dependency Injection
```python
_http_client = httpx.AsyncClient(limits=httpx.Limits(max_connections=10), timeout=10.0)
def get_http_client(): return _http_client
```

### Logic in Endpoints
```python
# Check-in
frame = await download_image_async(request.image_url, http_client)

# Enrollment
for url in request.images_urls:
    frame = await download_image_async(url, http_client)
```

## 3. Data Schemas
```python
class CheckinRequest(BaseModel):
    image_url: Optional[str] = None
    image_base64: Optional[str] = None

class EnrollmentBatchRequest(BaseModel):
    images_urls: Optional[List[str]] = None
    images_base64: Optional[List[str]] = None
```

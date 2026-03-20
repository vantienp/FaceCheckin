# API Specification for Internal System (IS) Integration

## 1. Overview
The AI Biometric Service supports receiving images in three formats:
- **Base64** (Preferred for IS testing)
- **URL** (Azure Blob or internal CDN)
- **Multipart/form-data** (Used by AI Dashboard)

Base64 strings can optionally include the Data URI prefix (e.g., `data:image/jpeg;base64,...`).

## 2. Check-in API
**Endpoint:** `POST /api/v1/checkin/process`
**Content-Type:** `application/json`

### Request Payload
```json
{
  "image_base64": "...", // Priority 1
  "image_url": "..."      // Priority 2 (fallback)
}
```

### Response (SUCCESS)
```json
{
  "status": "SUCCESS",
  "employee_id": "EMP001",
  "name": "Nguyen Van A",
  "score": 0.985,
  "reason": null
}
```

### Response (FAILED/SPAM/UNRECOGNIZED)
```json
{
  "status": "FAILED",
  "employee_id": null,
  "name": null,
  "score": null,
  "reason": "Spoof detected or face not match"
}
```

## 3. Enrollment API (Batch)
**Endpoint:** `POST /api/v1/enroll/batch`
**Content-Type:** `application/json`

### Request Payload
```json
{
  "employee_id": "EMP001",
  "name": "Nguyen Van A",
  "department": "IT",
  "images_base64": [
    "b64_pose_1",
    "b64_pose_2",
    "b64_pose_3",
    "b64_pose_4",
    "b64_pose_5"
  ],
  "images_urls": null // Optional fallback
}
```

### Response
```json
{
  "status": "SUCCESS",
  "reason": null
}
```

## 4. Best Practices for Base64
- **Resolution**: Recommended max width 1280px.
- **Format**: JPEG with quality ~0.8 is recommended to reduce payload size.
- **Timeout**: Large payloads may take longer to transfer; ensure client-side timeout is at least 30s.

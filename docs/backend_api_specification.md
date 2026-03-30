# Internal Check-in System – Backend API Specification (Extended)

**Focus: Management, Debug, Integration với Internal System (IS)**

---

# 1. Mục tiêu

Tài liệu này định nghĩa các API bổ sung cho hệ thống AI Service nhằm:

- hỗ trợ **quản lý user (CRUD + embeddings)**
- cung cấp **log & debug**
- cho phép **Internal System (IS) can thiệp**
- đảm bảo hệ thống **production-ready**

Các API này **bắt buộc** nếu muốn tích hợp vào hệ thống IS thực tế.

---

# 2. Nguyên tắc thiết kế API

- RESTful
- JSON response
- Stateless
- Tách rõ:
  - **Recognition APIs** (đã có)
  - **Management APIs** (plan)

---

# 3. LOG MANAGEMENT API

## 3.1 GET /logs

### Mục đích

- Xem lịch sử:
  - check-in
  - enrollment
  - failed
  - spam

👉 Quan trọng để:

- debug sai nhận diện
- audit hệ thống
- phân tích behavior

---

### Request

```http
GET /logs?type=checkin&employee_id=E001&from=2026-01-01&to=2026-01-02
```

### Query Params

| Param       | Type     | Description                      |
| ----------- | -------- | -------------------------------- |
| type        | string   | checkin / enroll / failed / spam |
| employee_id | string   | filter theo user                 |
| from        | datetime | start time                       |
| to          | datetime | end time                         |

---

### Response

```json
[
  {
    "timestamp": "2026-03-20T10:00:00",
    "type": "checkin",
    "employee_id": "E001",
    "score": 0.87,
    "liveness": true,
    "reason": null
  }
]
```

---

### Ghi chú

👉 `reason` cực kỳ quan trọng:

| reason     | meaning         |
| ---------- | --------------- |
| low_score  | similarity thấp |
| no_face    | không detect    |
| spoof      | fake face       |
| multi_face | nhiều người     |

👉 nhưng đối với hệ thống, cần phân tích và xem xét hệ thống hiện tại để trả về vừa đủ thông tin, nếu trả về đầy đủ các trường `liveness`, `reason` quá chi tiết dẫn đến việc phải thay đổi nhiều trong mã nguồn và có thể làm chậm hệ thống (Tài nguyên triển khai hệ thống hạn chế).

---

# 4. USER MANAGEMENT API

## 4.1 GET /users

### Mục đích

- Lấy danh sách user
- hiển thị UI quản lý

---

### Response

```json
[
  {
    "employee_id": "E001",
    "name": "Nguyen Van A",
    "embedding_count": 5,
    "created_at": "2026-03-01"
  }
]
```

---

## 4.2 GET /users/{id}

```http
GET /users/E001
```

### Response

```json
{
  "employee_id": "E001",
  "name": "Nguyen Van A",
  "embeddings": 5,
  "last_checkin": "2026-03-20T09:00:00"
}
```

---

## 4.3 PUT /users/{id}

### Mục đích

- update metadata (KHÔNG ảnh hưởng embedding)

```http
PUT /users/E001
```

```json
{
  "name": "Nguyen Van B"
}
```

---

## 4.4 DELETE /users/{id}

### Mục đích

⚠️ Quan trọng:

- Xoá:
  - SQLite metadata
  - FAISS embeddings

---

### Flow BE

```text
delete from SQLite
↓
remove all vectors in FAISS
↓
rebuild index (nếu cần)
```

---

## 4.5 POST /users/{id}/reenroll

### Mục đích (RẤT QUAN TRỌNG)

- đăng ký lại khuôn mặt

---

### Flow

```text
delete old embeddings
↓
receive new frames
↓
create new embeddings
↓
save vào FAISS
```

---

# 5. SYSTEM CONFIG API

## 5.1 GET /config

```json
{
  "similarity_threshold": 0.45,
  "liveness_threshold": 0.5,
  "min_face_ratio": 0.2,
  "max_face_ratio": 0.45,
  "anti_spam_seconds": 10
}
```

---

## 5.2 PUT /config

### Mục đích

- điều chỉnh realtime
- không cần restart

---

# 6. SYSTEM STATUS API

## 6.1 GET /health

### Mục đích

- monitor system

```json
{
  "camera": true,
  "model_loaded": true,
  "faiss_loaded": true,
  "uptime": 12345
}
```

---

# 7. STATISTICS API

## 7.1 GET /stats

### Mục đích

- dashboard

```json
{
  "total_checkin": 100,
  "failed": 10,
  "success_rate": 0.9
}
```

---

# 8. SECURITY & INTEGRATION (RẤT QUAN TRỌNG)

## 8.1 API Key / Token

IS cần gọi API:

```text
Authorization: Bearer <token>
```

👉 sử dụng API Key

---

## 8.2 Audit Log

Không cho phép:

```text
edit log
```

→ logs phải immutable.

---

# 9. Tóm tắt API cần có

| Group  | API         |
| ------ | ----------- |
| Logs   | GET /logs   |
| Users  | CRUD        |
| Config | GET/PUT     |
| Health | GET /health |
| Stats  | GET /stats  |

---

# 10. Kết luận

Các API này giúp hệ thống:

- dễ debug
- dễ quản lý
- dễ tích hợp với IS
- sẵn sàng production

---

# 11. Gợi ý triển khai

- Auth: API Key
- Logging: file + DB

---

**Đây là phần core backend của AI Service, bắt buộc phải phân tích và thêm các phần còn thiếu trước khi tích hợp với Internal System.**

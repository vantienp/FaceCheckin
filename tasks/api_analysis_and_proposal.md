# Phân Tích & Đề Xuất Bổ Sung API Cho Hệ Thống Face Check-in

**Người thực hiện:** Senior AI Engineer (Gemini CLI)
**Ngày:** 2026-03-24
**Trạng thái:** Đề xuất (Proposal)

---

## 1. Đặt Vấn Đề

Dựa trên tài liệu `@docs/backend_api_specification.md` và yêu cầu thực tế từ `@tasks/request.md`, tôi đã tiến hành phân tích hệ thống hiện tại. Mục tiêu là biến một AI Service "xương cá" thành một hệ thống **Production-ready**, có khả năng quản trị, giám sát và tích hợp tốt với hệ thống nội bộ (Internal System - IS).

## 2. Phân Tích Tính Cần Thiết

### 2.1 Tại sao CẦN bổ sung?

- **Khả năng Vận hành (Operational Excellence):** Hiện tại hệ thống thiếu các API để HR/Admin chỉnh sửa thông tin nhân viên (đổi tên, phòng ban) mà không cần xóa đi đăng ký lại.
- **Khả năng Debug (Observability):** Việc chỉ lưu log check-in thành công là không đủ. Để cải thiện độ chính xác, dev/QC cần biết **tại sao** một lần check-in thất bại (do score thấp, do liveness fail, hay do không detect được mặt).
- **Tính Linh hoạt (Agility):** Các tham số như `similarity_threshold` hay `liveness_threshold` cần được tinh chỉnh thường xuyên trong giai đoạn đầu. Việc thay đổi trong `config.yaml` rồi restart service là quá rủi ro và gây gián đoạn.
- **Tích hợp (Integration):** IS cần một interface chuẩn để đồng bộ dữ liệu và theo dõi trạng thái service từ xa.

### 2.2 Nếu KHÔNG bổ sung thì sao?

- Hệ thống sẽ là một "hộp đen". Khi có sự cố nhận diện sai, chúng ta không có dữ liệu để giải trình hoặc cải tiến.
- Mọi thay đổi nhỏ về metadata người dùng đều phải can thiệp trực tiếp vào Database (SQLite), dễ gây sai lệch dữ liệu giữa SQLite và FAISS.

---

## 3. Đánh Giá Tác Động

### 3.1 Hiệu năng (Performance)

- **Truy vấn Log/User:** Với số lượng nhân viên < 10,000, SQLite xử lý cực nhanh. Nếu đánh Index đúng (theo `employee_id`, `timestamp`), các API này không gây ảnh hưởng đến luồng AI chính.
- **Cập nhật FAISS:** Việc xóa/thêm vector trong FAISS (IndexFlatIP) cho quy mô này mất khoảng vài chục mili giây. Không gây lag cho luồng check-in.
- **Config API:** Thay đổi biến trong bộ nhớ (In-memory) gần như tức thời.

### 3.2 Logic Nghiệp vụ (Business Logic)

- **Tách biệt trách nhiệm:** BE-AI chỉ quản lý "khuôn mặt" và "log tạm thời" (30 ngày). IS quản lý "nhân sự" và "bảng công". Sự tách biệt này là hợp lý.
- **Bảo mật:** Việc thêm API Key/Token là bắt buộc để tránh việc client lạ gọi API xóa user hoặc sửa config.

---

## 4. Đề Xuất Cải Tiến Cụ Thể

Dựa trên bản spec gợi ý, tôi đề xuất các thay đổi thực tế sau:

### 4.1 Nâng cấp Database (SQLite)

Cần bổ sung các trường sau vào bảng `check_in_logs`:

- `type`: (checkin, enroll, re-enroll)
- `liveness_score`: Điểm số từ model MiniFASNet.
- `reason`: Mã lỗi (low_score, spoof, no_face, multi_face).
- `metadata`: Lưu thông tin về thiết bị hoặc version của model lúc đó.

### 4.2 Chi tiết các API quan trọng nhất

| API                         | Mức độ ưu tiên      | Ghi chú từ Senior                                                                       |
| :-------------------------- | :------------------ | :-------------------------------------------------------------------------------------- |
| `GET /logs`                 | **P0 (Cực cao)**    | Cần hỗ trợ filter theo `type` và `reason` để debug (không bao gồm phần 4.3).            |
| `PUT /users/{id}`           | **P1 (Cao)**        | Chỉ cho phép sửa `name`, `department`. Không được sửa `employee_id`.                    |
| `POST /users/{id}/reenroll` | **P1 (Cao)**        | Xóa embedding cũ trong FAISS trước khi thêm mới. Tránh trùng lặp.                       |
| `GET/PUT /config`           | **P2 (Trung bình)** | Cần có cơ chế lưu lại vào file sau khi sửa để không mất khi restart.                    |
| `GET /health`               | **P1 (Cao)**        | Ngoài CPU/RAM, cần check: Camera stream còn sống không? FAISS có load được index không? |

### 4.3 Quản lý Ảnh (Debug Image)

- Hiện tại hệ thống lưu ảnh check-in. Cần một cơ chế tự động xóa ảnh cũ > 30 ngày để tiết kiệm ổ cứng (đặc biệt nếu chạy trên Raspberry Pi).
- Cần thêm cơ chế lưu 1 ảnh chính diện khi thực hiện enrollment để HR có thể check.
- API `GET /logs` nên trả về link ảnh để UI có thể hiển thị ảnh lúc check-in lỗi.

_Phần 4.3 này tạm thời sẽ chỉ define document nếu có, không thực hiện code vì phần này BA của dự án sẽ quyết định sau_

---

## 5. Kết Luận & Hướng Đi Tiếp Theo

Việc bổ sung các API quản lý là **đầu tư xứng đáng** để biến hệ thống từ một bản demo thành một sản phẩm thực thụ.

**Kế hoạch thực hiện:**

1.  Cập nhật Schema SQLite (Thêm các trường `type`, `reason`, `liveness_score`).
2.  Cập nhật `CheckinRepository` để log đầy đủ thông tin hơn.
3.  Triển khai bộ API CRUD cho User trong `admin.py`.
4.  Xây dựng System Config service để quản lý tham số realtime.
5.  Viết API Health check tích hợp giám sát phần cứng.

---

_Tài liệu này được soạn thảo để xin ý kiến phê duyệt trước khi bắt đầu implementation._

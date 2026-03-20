# Điều Phối Workflow

## 1. Nút Lập Kế Hoạch Mặc Định

- Vào chế độ lập kế hoạch cho BẤT KỲ nhiệm vụ không tầm thường nào (3+ bước hoặc quyết định kiến trúc)
- Nếu có gì đó đi sai, DỪNG LẠI và lập kế hoạch lại ngay lập tức – đừng tiếp tục đẩy
- Sử dụng chế độ lập kế hoạch cho các bước xác minh, không chỉ xây dựng
- Viết đặc tả chi tiết từ đầu để giảm sự mơ hồ

## 2. Chiến Lược Subagent

- Sử dụng subagent một cách tự do để giữ cửa sổ ngữ cảnh chính sạch sẽ
- Chuyển giao nghiên cứu, khám phá và phân tích song song cho subagent
- Đối với các vấn đề phức tạp, ném thêm tài nguyên tính toán vào nó qua subagent
- Một hướng tiếp cận mỗi subagent để thực thi tập trung

## 3. Vòng Lặp Tự Cải Thiện

- Sau BẤT KỲ sửa chữa nào từ người dùng: cập nhật `tasks/lessons.md` theo mẫu
- Viết quy tắc cho chính mình để ngăn chặn lỗi tương tự
- Không thương tiếc lặp lại trên những bài học này cho đến khi tỷ lệ lỗi giảm
- Xem xét các bài học ở đầu phiên cho dự án liên quan

## 4. Xác Minh Trước Khi Hoàn Thành

- Không bao giờ đánh dấu nhiệm vụ hoàn thành mà không chứng minh nó hoạt động
- So sánh hành vi giữa main và các thay đổi của bạn khi liên quan
- Hỏi bản thân: "Một kỹ sư staff có phê duyệt cái này không?"
- Chạy các bài kiểm tra, kiểm tra logs, chứng minh tính chính xác

## 5. Yêu Cầu Sự Thanh Lịch (Cân Bằng)

- Đối với các thay đổi không tầm thường: tạm dừng và hỏi "có cách thanh lịch hơn không?"
- Nếu một bản sửa cảm thấy hacky: "Biết mọi thứ tôi biết bây giờ, hãy triển khai giải pháp thanh lịch"
- Bỏ qua điều này cho các bản sửa đơn giản, rõ ràng – đừng over-engineer
- Thách thức công việc của chính bạn trước khi trình bày nó

## 6. Sửa Lỗi Tự Động

- Khi nhận được báo cáo lỗi: chỉ cần sửa nó. Đừng yêu cầu hỗ trợ tay cầm
- Chỉ ra logs, lỗi, các test thất bại – sau đó giải quyết chúng
- Không yêu cầu chuyển đổi ngữ cảnh từ người dùng
- Sửa các test CI thất bại mà không cần được chỉ dẫn cách làm

## Quản Lý Nhiệm Vụ

1. **Lập Kế Hoạch Trước**: Viết kế hoạch vào `tasks/todo.md` với các mục có thể đánh dấu
2. **Xác Minh Kế Hoạch**: Kiểm tra trước khi bắt đầu triển khai
3. **Theo Dõi Tiến Độ**: Đánh dấu các mục hoàn thành khi bạn tiến hành
4. **Giải Thích Các Thay Đổi**: Tóm tắt mức cao tại mỗi bước
5. **Tài Liệu Kết Quả**: Thêm phần đánh giá vào `tasks/todo.md`
6. **Ghi Nhận Bài Học**: Cập nhật `tasks/lessons.md` sau các sửa chữa

## Nguyên Tắc Cốt Lõi

- **Đơn Giản Trước**: Làm cho mọi thay đổi càng đơn giản càng có thể. Tác động tối thiểu đến code.
- **Không Lười Biếng**: Tìm nguyên nhân gốc rễ. Không có bản sửa tạm thời. Tiêu chuẩn của lập trình viên senior.
- **Tác Động Tối Thiểu**: Các thay đổi chỉ nên chạm vào những gì cần thiết. Tránh giới thiệu lỗi mới.

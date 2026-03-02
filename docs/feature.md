1. Hiện tại model dường như detect được nhiều hơn một khuôn mặt trên camera, cần tạo script để chỉ lấy khuôn mặt có điểm lớn nhất, to rõ nhất cho bất kỳ quá trình đăng ký hoặc checkin nào
2. Có vẽ như hiện tại đang lấy 5 frame nhưng là 5 frame liên tục và tự động. Cần tạo một button để lấy 5 frame thủ công, gồm 2 frame chính diện, 1 frame góc mặt trái, 1 frame góc mặt phải, một frame góc chính diện hơi xa. -> Optional vì hệ thống checkin đang có cũng không sử dụng lấy từng frame mà thực hiện như hiện tại.
3. Sử dụng SQL Lite để lưu metadata bao gồm họ tên nhân viên, thời gian checkin -> cần phân tích kỹ để đưa ra các quyết định, xin HR một file, BA để define thêm nghiệp vụ. (cần phân tích rõ flow tích hợp để lấy metadata + xuất file)
   AI note:
   Nếu bạn muốn mình build tiếp, mình có thể làm:

• migration versioning cho SQLite
• batch sync checkin → IS API
• anti-duplicate checkin logic
• health check storage module
• unit test template cho repo 4. Viết API để tích hợp 5. Bechmark hiện năng, tài nguyên

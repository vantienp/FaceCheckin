1. Đối với BE

- Cần thêm việc đánh dấu check in và check out, check in và check out chung một flow, chỉ khác nhau status. Phân tích thêm việc nếu chỉ có

- Cần có các enpoit API để phía hệ thống Internal System của công ty có thể gọi đến lấy dữ liệu hằng ngày (ID, N).

2. Đối với UI

- Phần live result thì cần hiển thị thêm thông báo checkin thành công.

- Vì có phần check out nên cần phải thên button để switch giữa check in và check out.

- Thêm một card nhỏ chứa thông tin các nhân viên đã checkin thành công (tên + time là đủ). Có thể card đó chỉ cần hiển thị 1 dòng cho thông tin của nhân viên vừa check in/ check out gần nhất thôi để tiết kiệm diện tích. -> phân tích thiết kế thêm.

- Phần camera review hiện tại không có khung bbox hoặc một khung thiếu (khung chỉ có 4 góc vuông, các cạnh được lượt bỏ), nên khi đưa khuôn mặt vào camera không rõ được hệ thống nhận diện được khuôn mặt như thế nào. --> Phần này nếu muốn thêm khung bbox hoặc khung thiếu thì cần xem xét kỹ vì có thể gây nặng hệ thống, để triển khai cuối cùng khi đã phân tích và cân nhắc đầy đủ.

okay, mọi thứ đã chạy được nhưng có một số vấn đề sau:

1. Phần camera preview đang quá to, phần Employee Enrollment bị đẩy xuống dưới khiến UI của PoC trông rất khó chịu.

--> Cần phân tích và thiết kế lại sao cho: Phần camera preview nhỏ lại so với hiện tại một chút, đưa phần Employee Enrollment sang bên trái (camera prewview ở giữa, các phần còn lại bên phải).

2. Phần hiển thị check-in thành công màu xanh đang hiển thị trong camera preview thay vì ở trong Live Result.

--> Đưa lại phần hiển thị kết quả check-in thành công vào trong Live Result.

3. Giúp tôi xoá sạch dữ liệu trong database để thực hiện kiểm thử từ đầu.

---

Note:

1. file @./docs/note.md chứa những lưu ý và những lỗi tôi từng mắc phải cũng như những gợi ý để tránh sai.

2. file @./docs/Skeleton Project.md cho biết tổng quan và hướng dẫn dự án, file @./docs/Flow System.md chứa các hướng dẫn về flow của hệ thống (có thể có sai sót), file @./docs/InsightFace.md chứa các hướng dẫn tham khảo code của InsightFace Repo mà ở đó các mã nguồn cần thiết tôi đã copy về và đặt trong @./app/insightface_utils/.., file @./docs/model_detail.md chứa các input và output của model onnx mà tôi đã dùng https://netron.app/ để xem, file @./docs/scrfd_research.md chứa một số research của tôi về mô hình detect scrfd_500m_bnkps.onnx (có thể có sai sót), có một mô hình scrfd nữa mà tôi mới thêm vào là scrfd_2.5g.onnx (input và output của model cũng được trình bày trong @./docs/model_detail.md).
3. đọc file @./skills/GUIDE.md để tìm skills phù hợp nếu cần.

### Request:

okay, tôi có một số yêu cầu thêm về các endpoint API này:

- thêm Get employee/{employee_id} để lấy thông tin 1 user.
- thêm get employee_log/{employee_id} để lấy thông tin check-in của 1 user
- đã kiểm tra được trạng thái của các model hay chưa? (Get health check model) để có thể kiểm tra và dễ dàng biết được model nào đang gặp lỗi khi có bug.

-> Tôi cần bạn lên plan chi tiết trước để duyệt trước khi tiến hành các thay đổi.

---

> Note:
>
> 1.  file @./docs/note.md chứa những lưu ý và những lỗi tôi từng mắc phải cũng như những gợi ý để tránh sai.
> 2.  file @./docs/Skeleton Project.md cho biết tổng quan và hướng dẫn dự án, file @./docs/Flow System.md chứa các hướng dẫn về flow của hệ thống (có thể có sai sót), file @./docs/InsightFace.md chứa các hướng dẫn tham khảo code của InsightFace Repo mà ở đó các mã nguồn cần thiết tôi đã copy về và đặt trong @./app/insightface_utils/.., file @./docs/model_detail.md chứa các input và output của model onnx mà tôi đã dùng <https://netron.app/> để xem, file @./docs/scrfd_research.md chứa một số research của tôi về mô hình detect scrfd_500m_bnkps.onnx (có thể có sai sót), có một mô hình scrfd nữa mà tôi mới thêm vào là scrfd_2.5g.onnx (input và output của model cũng được trình bày trong @./docs/model_detail.md).
> 3.  đọc file @SKILL_GUIDE.md để tìm skills phù hợp nếu cần.

### Request:

Tôi có một file @docs/backend_api_specification.md , trong đó là một số các định nghĩa bổ sung các API cho hệ thống BE-AI Service, biến nó thành một service BE thực thụ.

Bản thân tài liệu này là tôi đi tham khảo chứ không phải một yêu cầu từ cấp trên hay BA, hay yêu cầu dự án.

Tôi cần bạn đứng ở vai trò một senior kỳ cựu nhìn nhận xem là có thật sự cần phải bổ sung hay không? nếu bổ sung thì được gì, ảnh hưởng đến hiệu năng hệ thống như thế nào? nếu không thì ảnh hưởng như thế nào? business logic ảnh hưởng như thế nào nếu thêm hoặc không?

Service BE-AI này được định hướng trở thành một service chịu trách nhiệm chính cho việc thực hiện check-in bằng khuôn mặt cho nhân viên trong công ty, không lưu trữ nhiều vì phía BE của hệ thống Internal System (IS) sẽ là nơi lưu chính các vấn đề về data (ở server BE-AI này chỉ save data check-in ở SQLite trong 30 ngày sau đó sẽ reset, chỉ lưu data thông tin nhân viên và data embed của nhân viên đó). Mặc dù vậy vẫn cần những api quản lý thông tin, chỉnh sửa thông tin của user (data check-in không được chỉnh sửa) để phòng nhân sự có thể chỉnh sửa, những log, error QC check, dev debug,...

Vì vậy ở vai trò senior của mình hãy phân tích xem những api và những trường dữ liệu trả về trong hệ thống hiện tại và file gợi ý @docs/backend_api_specification.md có phù hợp hay không? hoặc nên thêm cái nào, sửa cái nào,... để hệ thống tốt hơn.

Sau khi đã phân tích hãy viết cho tôi một document tại folder @tasks/ nêu lên những phân tích, đề xuất.

---

> Note:
>
> 1.  file @./docs/note.md chứa những lưu ý và những lỗi tôi từng mắc phải cũng như những gợi ý để tránh sai.
> 2.  file @./docs/Skeleton Project.md cho biết tổng quan và hướng dẫn dự án, file @./docs/Flow System.md chứa các hướng dẫn về flow của hệ thống (có thể có sai sót), file @./docs/InsightFace.md chứa các hướng dẫn tham khảo code của InsightFace Repo mà ở đó các mã nguồn cần thiết tôi đã copy về và đặt trong @./app/insightface_utils/.., file @./docs/model_detail.md chứa các input và output của model onnx mà tôi đã dùng <https://netron.app/> để xem, file @./docs/scrfd_research.md chứa một số research của tôi về mô hình detect scrfd_500m_bnkps.onnx (có thể có sai sót), có một mô hình scrfd nữa mà tôi mới thêm vào là scrfd_2.5g.onnx (input và output của model cũng được trình bày trong @./docs/model_detail.md).
> 3.  đọc file @SKILL_GUIDE.md để tìm skills phù hợp nếu cần.

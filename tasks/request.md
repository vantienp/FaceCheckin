okay, sau khi hoàn thiện các thay đổi trong phase 1 và 2 được đề cập trong @todo.md thì khi run khâu check-in hoạt động rất tốt, cải thiện hiệu xuất rõ ràng.

Tuy nhiên, khi thử phần enroll thì gặp vấn đề:

Khi điền đầy đủ các thông tin vào ô input và ấn button để start enrollment thì bị lỗi. Khi này điều chúng ta muốn thấy đó là sự thay đổi của phần enroll để có thể chụp từng góc của khuôn mặt theo hướng dẫn, nhưng khi này UI chớp một cái rất nhanh, tôi chỉ kịp thấy và biết rằng có sự thay đổi UI để cho chụp nhưng sau khi chớp rất nhanh như vậy thì UI lại trở về ban đầu, các ô input được xoá sạch, nút enroll cũng trở lại như cũ và không có điều gì xảy ra cả.

==> Cần phân tích lại mã nguồn liên quan đến bước enroll để nó thật sự hoạt động. Hãy tiến hành phân tích và xác định lỗi, sau đó lên kế hoạch fix lỗi.

\*Lưu ý: chỉ có phần enroll gặp lỗi phần check-in tôi cảm thấy nó đang rất tốt.

---

Note:

1.  file @./docs/note.md chứa những lưu ý và những lỗi tôi từng mắc phải cũng như những gợi ý để tránh sai.

2.  file @./docs/Skeleton Project.md cho biết tổng quan và hướng dẫn dự án, file @./docs/Flow System.md chứa các hướng dẫn về flow của hệ thống (có thể có sai sót), file @./docs/InsightFace.md chứa các hướng dẫn tham khảo code của InsightFace Repo mà ở đó các mã nguồn cần thiết tôi đã copy về và đặt trong @./app/insightface_utils/.., file @./docs/model_detail.md chứa các input và output của model onnx mà tôi đã dùng <https://netron.app/> để xem, file @./docs/scrfd_research.md chứa một số research của tôi về mô hình detect scrfd_500m_bnkps.onnx (có thể có sai sót), có một mô hình scrfd nữa mà tôi mới thêm vào là scrfd_2.5g.onnx (input và output của model cũng được trình bày trong @./docs/model_detail.md).

3.  đọc file @SKILL_GUIDE.md để tìm skills phù hợp nếu cần.

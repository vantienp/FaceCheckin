Okay, bắt đầu với phase này thì cần khá nhiều thay đổi về chức năng lẫn UX/UI cho hệ thống, cần cẩn trọng phân tích tất cả các thành phần hiện tại và lên kế hoạch kỹ trước khi bắt đầu làm gì đó ở phase này.

---

Bắt đầu với việc phân tích kho lưu trữ này và những ý tưởng, yêu cầu được liệt kê dưới đây sau đó tạo kế hoạch triển khai từng bước để thêm xác thực. Chưa được chỉnh sửa bất kỳ tệp nào!

## 1. Thay đổi khi Enrollment

Đối với việc Enrollment, thay vì lấy tự động các frame và trích xuất embedding trung bình thì sẽ tiến hành lấy từng frame với mỗi frame sẽ là mỗi góc mặt khác nhau của user.

- Khía cạnh phân tích hệ thống (phía server và AI) đã được nêu rõ trong file @docs/face_pose.md .
- Khía cạnh UX/UI, khi điền đầy đủ thông tin và bấm Enrollment thì sẽ bắt đầu hiện lên một button với lần lượt hiển thị trong button là số từ 1 - 5 và phần text ví dụ "1 - Frontal" ngay phía dưới camera preview để user căn chỉnh khuôn mặt và khi ấn vào button đó thì tiến hành capture frame lại và chuyển sang tiếp theo với góc mặt khác. (đối với check-in thì không cần)

-> Với thay đổi như vậy, sẽ hi vọng cải thiện hiệu năng của hệ thống

\*Lưu ý: Giữ nguyên các phần liên quan đến liveness, tuy hiện tại set ở mức 0 hoặc bỏ qua, nhưng khi hệ thống hoàn thiện sẽ phải bắt buộc sử dụng.

## 2. Thay đổi trong camera preview

Đối với camera preview cần thêm một khung face guide với tỉ lệ % sao cho phù hợp với nhiều frame camera. Các phân tích cụ thể được viết trong file @docs/face_guide.md , tóm gọn lại yêu cầu của tôi đối với phần này như sau:

- Cần có một khung hình vuông để đảm bảo user đưa khuôn mặt vào trong khung để căng chỉnh, đảm bảo khoảng cách vừa đủ và khi crop sẽ có chất lượng tốt nhất.
- Kích thước của khung là theo một tỉ lệ % nhất định được đề cập trong file face_guide.md như đã nêu. Về phần khung thì cho một khung mảnh màu xanh (blue hoặc cyan) phía trong khung thì hình ảnh bình thường, phía ngoài khung thì thêm một lớp opacity hoặc làm tối, mục đích để tăng trải nghiệm và user dễ nhận biết cần đưa mặt vào trong khung hơn.
  --> Khi này nếu khuôn mặt user đã được xác định nằm trong khuôn thì mới tiến hành flow check-in. Vì vậy tôi nghĩ rằng việc xác định khuôn mặt user đã ở trong khung hay chưa nên tích hợp vào UX/UI thay vì service BE / AI để giảm tải.

==> Cấu trúc hệ thống giữ nguyên việc server BE / AI chỉ xử lý các phần liên quan đến 2 flow, các phần khác nếu có thể thì để UX/UI (phía FE) xử lý, miễn sao hợp lý.

# Bước đầu tiên:

Phân tích yêu cầu ở trên cùng các file cụ thể được đề cập và kho lưu trữ này sau đó tạo kế hoạch triển khai từng bước. Chưa được chỉnh sửa bất kỳ tệp code nào.

trả về:

- kế hoạch triển khai feature

- các file cần chỉnh sửa

- rủi ro tiềm ẩn

- chiến lược test

(1 file plan trong @docs/plans/ và kế hoạch triển khai cụ thể trong @tasks/todo.md)

---

Note:

1.  file @./docs/note.md chứa những lưu ý và những lỗi tôi từng mắc phải cũng như những gợi ý để tránh sai.

2.  file @./docs/Skeleton Project.md cho biết tổng quan và hướng dẫn dự án, file @./docs/Flow System.md chứa các hướng dẫn về flow của hệ thống (có thể có sai sót), file @./docs/InsightFace.md chứa các hướng dẫn tham khảo code của InsightFace Repo mà ở đó các mã nguồn cần thiết tôi đã copy về và đặt trong @./app/insightface_utils/.., file @./docs/model_detail.md chứa các input và output của model onnx mà tôi đã dùng <https://netron.app/> để xem, file @./docs/scrfd_research.md chứa một số research của tôi về mô hình detect scrfd_500m_bnkps.onnx (có thể có sai sót), có một mô hình scrfd nữa mà tôi mới thêm vào là scrfd_2.5g.onnx (input và output của model cũng được trình bày trong @./docs/model_detail.md).

3.  đọc file @SKILL_GUIDE.md để tìm skills phù hợp nếu cần.

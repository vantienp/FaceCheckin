1. fix việc không check-in/enroll được khi ngược sáng hoặc hơi tối. -> model nào hay cái gì chịu trách nhiệm cho việc không lấy được 5 point.

2. đọc document rồi des lại service tối ưu cho IS

3. des API cho IS

---

1. "Nút thắt cổ chai" mang tên Liveness Check (Kiểm tra thực thể)
   Trong file test_alignment.py, bạn chỉ chạy đến bước Detector và Aligner. Tuy
   nhiên, trong pipeline thực tế (FacePipeline.py), sau khi Align xong, hệ thống
   bắt buộc phải đi qua bước LivenessCheck.
   - Vấn đề về độ chính xác: Mô hình liveness (MiniFASNetV2) rất nhạy cảm. Nếu
     ảnh sau khi Align có góc nghiêng nhẹ hoặc độ tương phản không đúng ý đồ của
     model liveness, liveness_score sẽ cực thấp.
   - Vấn đề chặn đứng: Trong FacePipeline.py, nếu liveness_score < 0.3, hệ thống
     sẽ không thực hiện trích xuất embedding (embedding = None). Khi không có
     embedding, các bước sau (như so khớp với DB) hoàn toàn bị loại bỏ, dẫn đến
     việc không thể check-in.

--> Đã tắt hoàn toàn liveness bằng cách set ngưỡng về 0 và bỏ qua các bước so sánh trong @face_pipeline.py, @checkin_service.py, @matcher.py

2. Sự khác biệt về tài nguyên và độ trễ (Latency)

- Chạy đơn lẻ vs Chạy song song: File test của bạn chạy tuần tự một lần rồi
  nghỉ. Trong hệ thống thực tế, camera đẩy frame liên tục vào FrameBuffer,
  FacePipeline phải gánh thêm 2 mô hình AI nặng là LivenessCheck và
  FaceEmbedder.
- Quá tải CPU/RAM: Nếu bạn chạy trên thiết bị cấu hình thấp (như Raspberry
  Pi), việc chạy cùng lúc 4 mô hình AI (Detect, Align, Liveness, Embed) cộng
  với việc truy vấn Database (FAISS/SQLite) và UI sẽ khiến hệ thống bị
  "nghẹn". Khi đó, frame xử lý bị trễ so với thời gian thực, dẫn đến việc dữ
  liệu khuôn mặt bị cũ hoặc mờ do người dùng đã di chuyển.

3. Logic của Anti-Spam và Business Services
   Trong các dịch vụ thực tế như CheckinService hay EnrollmentService, có những
   ràng buộc khắt khe mà file test không có:

- Anti-Spam: Hệ thống có thể đang yêu cầu một khuôn mặt phải xuất hiện ổn định
  trong n frame liên tiếp hoặc có độ tin cậy cao trong một khoảng thời gian
  mới chấp nhận xử lý. Nếu người dùng cử động dù chỉ một chút, logic này có
  thể reset lại từ đầu.
- Ngưỡng so khớp (Threshold): Có thể ngưỡng nhận diện trong matcher.py đang để
  quá cao. Dù lấy được embedding, nhưng nếu độ tương đồng không đạt (ví dụ >
  0.7), hệ thống sẽ coi là người lạ và không phản hồi gì trên giao diện, tạo
  cảm giác hệ thống "không hoạt động".

Tóm lại: File test của bạn chỉ chứng minh được "mắt" (Detector) và "cổ"  
 (Aligner) đang tốt. Hệ thống thực tế thất bại thường nằm ở "não" (Liveness  
 Check chặn không cho lấy embedding) hoặc do áp lực xử lý quá nhiều tác vụ cùng
lúc khiến hệ thống không phản hồi kịp.

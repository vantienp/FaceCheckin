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

---

1. Điểm so sánh embedding bao nhiêu là pass?
   - Ngưỡng mặc định: Trong file app/recognition/matcher.py, ngưỡng
     similarity_threshold đang để mặc định là 0.55 (Cosine Similarity).
   - Thực tế: Với mô hình MobileFaceNet (w600k_mbf.onnx), điểm số 0.55 là mức  
     trung bình thấp. Thông thường, để hệ thống an toàn, ngưỡng này nên là 0.7 -
     0.8. Tuy nhiên, nếu bạn thấy khó nhận diện, việc để 0.55 là mức khá "dễ dãi"
     rồi. Nếu điểm thực tế của bạn thấp hơn 0.55, có nghĩa là góc mặt hoặc chất  
     lượng ảnh Align đang rất tệ.

2. Bao nhiêu frame được cho vào so sánh?
   Hệ thống xử lý rất khác nhau giữa 2 chế độ:

- Khi Check-in (Thời gian thực):
  - Hệ thống chỉ lấy 1 frame duy nhất tại mỗi chu kỳ 0.5 giây để so khớp.
  - Nó chọn khuôn mặt có diện tích lớn nhất trong frame đó (giả định là
    người đứng gần camera nhất) để Align và trích xuất Embedding.
  - Vấn đề: Nếu đúng lúc frame đó mặt bạn hơi nghiêng hoặc mờ do chuyển
    động, hệ thống sẽ thất bại và phải đợi 0.5 giây sau mới thử lại với 1
    frame khác.

- Khi Enrollment (Đăng ký):
  - Hệ thống lấy 10 frame liên tiếp (trong khoảng 2 giây).
  - Nó lọc ra các khuôn mặt có điểm detection > 0.7 và liveness > 0.3.
  - Sau đó, nó chọn ra 5 mẫu tốt nhất (dựa trên điểm detection), trích xuất
    5 vector embedding và thực hiện tính trung bình (averaging) để tạo ra 1
    vector đại diện cuối cùng.
  - Ưu điểm: Cách làm này giúp vector đăng ký rất ổn định.
  - Nhược điểm: Nếu lúc đăng ký bạn không nhìn thẳng, vector trung bình này
    sẽ bị lệch (biased) theo hướng nghiêng đó, khiến việc check-in nhìn
    thẳng sau này trở nên khó khăn hơn.

Tại sao vẫn chậm và khó khăn?
Dù đã bỏ qua Liveness, có 2 khả năng lớn đang xảy ra:

1.  Chất lượng Alignment (Căn chỉnh):
    - Nếu 5 điểm landmark bị lệch dù chỉ vài pixel (do ảnh mờ hoặc ánh sáng
      làm mất nét mũi/mắt), bước Align sẽ tạo ra một khuôn mặt bị méo hoặc
      lệch tâm.
    - Mô hình Embedding cực kỳ nhạy cảm với việc khuôn mặt có nằm đúng vị trí
      chuẩn (của ArcFace template) hay không. Chỉ cần lệch một chút, điểm
      similarity sẽ tụt từ 0.9 xuống dưới 0.5 ngay lập tức.
2.  Tư thế mặt (Pose):
    - Hệ thống hiện tại chỉ lấy "Best Face" dựa trên diện tích (Area) và điểm
      Detection (Score). Nó chưa hề kiểm tra xem mặt đó có đang nhìn thẳng
      (Frontal) hay không.
    - Nếu bạn đăng ký bằng một mặt hơi nghiêng và check-in bằng mặt thẳng
      (hoặc ngược lại), khoảng cách vector sẽ rất lớn.

Lời khuyên: Bạn nên thử in ra log giá trị score trong hàm match của Matcher.py
để xem thực tế khi bạn đứng trước camera, điểm số nhảy trong khoảng nào. Nếu nó
thường xuyên nằm ở mức 0.3 - 0.4, vấn đề chắc chắn nằm ở khâu
Landmark/Alignment không chuẩn.

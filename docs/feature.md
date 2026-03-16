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

--- Fix cam ---

BÁO CÁO PHÂN TÍCH: TỐI ƯU HÓA NHẬN DIỆN KHUÔN MẶT TRONG ĐIỀU KIỆN ÁNH SÁNG
KHÔNG LÝ TƯỞNG

1. Phân tích hiện trạng và Vấn đề
   Việc nhận diện khuôn mặt phụ thuộc cực kỳ lớn vào chất lượng đầu vào của hình
   ảnh. Các vấn đề bạn gặp phải trên laptop thường xuất phát từ:

- Dải động (Dynamic Range) thấp: Sensor của camera laptop thường rất nhỏ, khả
  năng xử lý sự chênh lệch giữa vùng quá sáng (ngược sáng) và vùng tối rất
  kém.
- Nhiễu hạt (Noise): Trong môi trường thiếu sáng, camera tự động tăng ISO, dẫn
  đến nhiễu hạt kỹ thuật số, làm mất các chi tiết đặc trưng (texture) mà model
  AI cần để trích xuất embedding.
- Model SCRFD 500M: Đây là bản thu gọn cực nhẹ (500M flops), ưu tiên tốc độ
  nên khả năng "chống chịu" với nhiễu và biến dạng hình ảnh do ánh sáng kém
  hơn các bản lớn hơn.

2. Nguyên nhân gốc rễ (Root Causes)
1. Ngược sáng (Backlight): Khi nguồn sáng mạnh nằm phía sau đối tượng, khuôn  
   mặt sẽ bị tối đen (underexposed). Detector không tìm thấy đủ độ tương phản
   để xác định các điểm mốc (landmarks).
1. Thiếu sáng (Low Light): Làm giảm độ sắc nét của các cạnh (edges). Thuật  
   toán Alignment sẽ định vị sai các điểm mắt, mũi, miệng, dẫn đến trích xuất
   vector đặc trưng bị sai lệch hoàn toàn.
1. Mất cân bằng trắng (White Balance): Ánh sáng văn phòng (thường là đèn vàng
   hoặc huỳnh quang) có thể làm thay đổi màu sắc da, ảnh hưởng đến bước  
   Liveness Check (chống giả mạo) vốn nhạy cảm với màu sắc.

1. Giải pháp Đề xuất

A. Giải pháp Phần cứng (Ưu tiên cho Raspberry Pi)

- Sử dụng Camera Module có HDR: Chọn các dòng camera hỗ trợ HDR (High Dynamic
  Range) cho Raspberry Pi (như IMX708 trên Camera Module 3). HDR sẽ giúp cân
  bằng vùng sáng và vùng tối trong cùng một khung hình.
- Hệ thống đèn trợ sáng (Active Lighting):
  - Lắp đặt vòng đèn LED (LED Ring) xung quanh camera để bù sáng trực tiếp
    vào mặt người dùng.
  - Sử dụng đèn hồng ngoại (IR LED) kết hợp Camera NoIR: Đây là giải pháp
    triệt để nhất cho môi trường tối, AI sẽ nhận diện dựa trên ảnh hồng
    ngoại (không phụ thuộc ánh sáng môi trường).
- Kính lọc (Lens Filter): Sử dụng kính lọc CPL để giảm phản chiếu ánh sáng từ
  trần nhà hoặc kính đeo mắt.

B. Giải pháp Phần mềm (Xử lý ảnh - Pre-processing)
Trước khi đưa ảnh vào Pipeline AI, cần bổ sung các bước sau:

1.  CLAHE (Contrast Limited Adaptive Histogram Equalization): Thuật toán cân
    bằng độ tương phản cục bộ. Khác với cân bằng histogram thông thường, CLAHE
    giúp làm rõ chi tiết khuôn mặt trong vùng tối mà không làm "cháy" vùng
    sáng.
2.  Gamma Correction: Điều chỉnh độ sáng một cách phi tuyến tính để kéo lại chi
    tiết trong các vùng trung tính và tối.
3.  Auto-Brightness/Gain Control: Tự động phân tích độ sáng của vùng chứa khuôn
    mặt (Face ROI) và điều chỉnh kỹ thuật số nếu ảnh quá tối.

C. Giải pháp Mô hình AI (Inference Optimization)

1.  Nâng cấp Model Detector: Hiện tại dự án có scrfd_2.5g.onnx. Model này nặng
    hơn nhưng chính xác và bền bỉ hơn nhiều trong điều kiện ánh sáng phức tạp  
    so với bản 500m.
2.  Cân chỉnh Threshold: Thiết lập ngưỡng tin cậy (Confidence Threshold) động.
    Nếu môi trường tối, có thể hạ thấp ngưỡng detection nhưng tăng cường bước  
    Validation ở các frame sau.
3.  Temporal Filtering (Lọc theo thời gian): Thay vì chỉ lấy 1 frame, hãy tích
    lũy thông tin từ 3-5 frame liên tiếp để giảm ảnh hưởng của nhiễu tức thời.

D. Giải pháp Bố trí (Physical Placement)

- Vị trí lắp đặt: Tránh đặt camera đối diện cửa sổ hoặc dưới đèn tuýp trực  
  diện.
- Góc nghiêng: Đặt camera hơi cao hơn tầm mắt và nghiêng xuống để tận dụng ánh
  sáng dội từ sàn nhà hoặc mặt bàn (thường đều hơn).

4. Kết luận & Khuyến nghị
   Vấn đề bạn gặp trên laptop là bình thường do giới hạn phần cứng. Khi chuyển
   sang Raspberry Pi với camera 8MP-16MP, chất lượng sẽ cải thiện đáng kể.

Khuyến nghị thực hiện ngay:

1.  Thử nghiệm thay scrfd_500m bằng scrfd_2.5g để xem mức độ cải thiện.
2.  Áp dụng thuật toán CLAHE (có sẵn trong OpenCV) vào bước tiền xử lý trong  
    app/vision/detector.py hoặc app/utils/image_ops.py.
3.  Nếu lắp đặt thực tế, bắt buộc phải có giải pháp đèn LED trợ sáng để đảm bảo
    hệ thống hoạt động ổn định 24/7 bất kể thời tiết/ánh sáng văn phòng.

---

Người thực hiện: Gemini CLI (Senior AI Engineer)

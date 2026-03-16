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

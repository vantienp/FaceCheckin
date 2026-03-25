[
1\. Phân tích Frontend (Kích thước capture và Chất lượng Base64)

   - Về kích thước ảnh được capture:

    Ảnh được capture khi check-in/enrollment là ảnh có kích thước đầy đủ (full size) theo

  đúng thông số output của camera, cụ thể ở đây là 1280x720 (được config trong thuộc tính

  videoConstraints của component react-webcam tại file CameraView.tsx).

    Khung face guide (hay Pro Max Overlay) mà bạn thấy trên màn hình thực chất chỉ là các

  thẻ div được dùng CSS (gradient, mask, border) phủ lên trên để làm hiệu ứng UI

  (overlay) hướng dẫn người dùng. Hàm getScreenshot() của thư viện lấy trực tiếp frame   

  hình gốc từ video stream nên không thực hiện crop ảnh theo khung guide này.

   - Về chất lượng ảnh nén (Base64):

    Trong component Webcam, thuộc tính screenshotFormat được đặt là "image/jpeg". Tuy    

  nhiên, vì không truyền thuộc tính screenshotQuality nên thư viện react-webcam sẽ dùng  

  giá trị mặc định của hàm canvas.toDataURL() là 0.92 (tức là chất lượng 92%).

    Sau khi chụp, hàm fileToBase64 ở api.ts sử dụng FileReader.readAsDataURL() để parse  

  thẳng đối tượng File sinh ra thành dạng Base64. Do vậy, Frontend của chúng ta đang giữ 

  chất lượng gốc lúc chụp (92%), hoàn toàn không có cơ chế nén xuống mức 80% trước khi   

  gửi đi.

  2. Phân tích Service AI (Cách xử lý ảnh khi nhận được từ Frontend)

  Khi ảnh Base64 được Frontend gửi lên API (/checkin/process hoặc /enroll/batch), Backend

  sẽ có các luồng xử lý (pipeline) rất rõ ràng để đưa vào AI:

   1. Decode Base64: Tại file app/utils/image_ops.py, hàm base64_to_cv2 sử dụng

      cv2.imdecode để giải mã trực tiếp chuỗi Base64 thành mảng numpy (ma trận màu BGR). 

      Ảnh thu được ở bước này vẫn là toàn cảnh khung hình 1280x720.

   2. Phát hiện khuôn mặt (Detection): Toàn bộ ảnh 1280x720 được truyền cho model dò tìm 

      khuôn mặt (SCRFD). Model này sẽ quét toàn cảnh và trả về Bounding Box (khung tọa độ

      khuôn mặt) và Landmarks (5 điểm đặc trưng: 2 mắt, mũi, 2 khóe miệng). Nếu có nhiều 

      khuôn mặt trong ảnh, AI sẽ tự động gọi hàm select_largest_face để chọn ra khuôn mặt

      to nhất.

   3. Căn chỉnh và Crop (Alignment & Cropping): Đây là bước quan trọng nhất. AI không    

      crop thẳng theo khung hình vuông/chữ nhật của Bounding Box. Thay vào đó, class     

      FaceAligner (ở app/vision/alignment.py) sử dụng 5 điểm landmarks kết hợp thuật toán

      biến đổi affine (SimilarityTransform của skimage) để căn chỉnh lại khuôn mặt (xoay 

      cho 2 mắt nằm ngang hàng, đúng chuẩn template). Trong quá trình tính toán ma trận  

      này, ảnh cũng tự động được crop thẳng về kích thước 112x112 pixel bằng hàm

      cv2.warpAffine().

   4. Vào mạng Neural (Liveness & Embedder): Chính bức ảnh khuôn mặt đã được crop và căn 

      chuẩn tỉ lệ kích thước 112x112 này (biến aligned_face) mới được đưa tiếp vào mạng  

      nơ-ron:

      - Truyền cho LivenessCheck (MiniFASNetV2) để kiểm tra spoofing (chống giả mạo).    

      - Truyền cho FaceEmbedder (MobileFaceNet) để trích xuất ra embedding (vector đặc   

        trưng) thực hiện đối chiếu khuôn mặt.

  💡 Tóm lại:

  Frontend chụp ảnh rộng, chất lượng cao 1280x720 -> BE lấy ảnh quét tìm mặt -> Tự động  

  cắt + xoay mặt về chuẩn 112x112 -> Đưa vào các model kiểm tra cuối cùng. Toàn bộ luồng 

  không bị cản trở hay crop sai lệch bởi UI face guide trên Frontend.

Dưới đây là phân tích chi tiết để trả lời các câu hỏi của bạn về tính khả thi và sự

  đánh đổi:

  1. Ý tưởng này có khả thi không và có giúp hệ thống nhanh hơn?

   - Khả thi 100%: Ở Frontend, thay vì lấy thẳng chuỗi Base64 từ react-webcam, bạn có thể

     vẽ ảnh vừa chụp lên một thẻ <canvas> ẩn, sau đó thực hiện Crop (cắt) hoặc Resize    

     (thu nhỏ) rồi mới gọi canvas.toDataURL('image/jpeg', 0.8).

   - Tốc độ (Latency) được cải thiện ở 2 khía cạnh:

     1. Network: Base64 của ảnh 1280x720 thường nặng từ 150KB - 300KB. Việc giảm kích    

        thước xuống 640x480 kết hợp nén 80% sẽ kéo dung lượng xuống chỉ còn khoảng 30KB -

        50KB, giúp API nhận request gần như ngay lập tức.

     2. AI Inference: Model nhận diện khuôn mặt đầu tiên (SCRFD) hoạt động theo cơ chế   

        quét toàn bộ điểm ảnh. Ảnh 640x480 có số lượng điểm ảnh chỉ bằng 1/3 so với      

        1280x720. Thời gian quét (detect) của SCRFD trên Backend sẽ giảm đáng kể, tiết   

        kiệm CPU/GPU.

  2. Sự đánh đổi về chất lượng Check-in (Model có hoạt động tốt không?)

  Đây là phần cần lưu ý nhất. Việc giảm chất lượng/kích thước ảnh sẽ không làm giảm độ

  chính xác nếu bạn làm đúng cách, vì bản chất các model AI ở bước sau đã được thiết kế

  để nhận ảnh rất nhỏ.

  Cụ thể theo Pipeline của bạn:

   \* Model Liveness (Chống giả mạo) & Embedder (Trích xuất đặc trưng): Cả hai model này

     (MiniFASNetV2 và MobileFaceNet) chỉ nhận đầu vào cố định là 112x112 pixels. Dù bạn

     gửi ảnh 1280x720 hay 640x480, Backend cuối cùng cũng sẽ tìm cái mặt và cắt/resize nó

     về đúng 112x112.

   \* Chất lượng nén 80% (JPEG Quality): Mức 80% là "điểm ngọt" (sweet spot). Nó đủ để

     giảm dung lượng mạng nhưng chưa sinh ra nhiễu hạt (artifacts) quá nặng. Tuy nhiên,

     model Liveness khá nhạy cảm với ảnh bị nén nhòe (vì nó soi chi tiết lỗ chân lông, độ

     phản xạ ánh sáng để biết mặt thật hay màn hình điện thoại). Bạn giữ ở mức 80% - 85%

     là an toàn, không nên nén xuống 60% - 70% vì sẽ làm tăng tỷ lệ nhận diện nhầm ảnh

     giả mạo.

  💡 Lời khuyên: Hãy chọn "Crop" thay vì "Resize"

  Vì giao diện (UI) của bạn đã có sẵn khung Face Guide ép người dùng để mặt vào giữa màn 

  hình, phần rìa hai bên và bên trên/dưới hoàn toàn là phông nền (không có giá trị nhận  

  diện).

   1. Nếu bạn Resize (Thu nhỏ 1280x720 -> 640x360): Khuôn mặt trong ảnh bị thu nhỏ lại   

      theo. Nếu mặt người dùng bị thu nhỏ xuống dưới mức 112x112 pixel, khi Backend phóng

      to lên lại để đưa vào model 112x112, ảnh sẽ bị vỡ hạt (upscaling), làm giảm trầm   

      trọng độ chính xác.

   2. Nếu bạn Center Crop (Cắt lấy vùng trung tâm 640x640 hoặc 640x480): Bạn loại bỏ phần

      phông nền thừa, nhưng kích thước thật của khuôn mặt vẫn được giữ nguyên chất lượng 

      và độ nét như lúc chụp ở 720p.

  Kết luận: Idea của bạn rất tốt. Bạn nên dùng Canvas ở Frontend để Crop lấy vùng trung

  tâm (chỗ có khung guide) kèm theo việc nén JPEG 80%. Cách này giúp Base64 cực nhẹ,

  Backend chạy cực nhanh mà Model AI vẫn giữ được 100% độ chính xác như ban đầu.
]

---

1. Lấy bối cảnh tất cả các thiết bị sử dụng hệ thống này sẽ là các laptop và các thiết bị smartphone. Tạm bỏ qua trường hợp smartphone sẽ xử lý sau. Đối với tất cả các laptop hiện nay, camera thông dụng sẽ có chất lượng tối thiểu là HD vì vậy sẽ chọn giá trị 1280x720 là giá trị mặc định cho camera, nếu camera có chất lượng tốt hơn khi chụp ảnh với kích thước 1280x720 sẽ giúp hệ thống nhẹ hơn, nên đó là lý do con số 1280x720 được chọn set cứng ở thời điểm hiện tại.

2. Đối với việc chụp, crop ảnh, nén và encode:

- Như đã nói ở trên, ảnh sẽ được chụp với kích thước 1280x720 (kích thước tiêu chuẩn) sau đó sẽ thực hiện center crop về 640x640, lý do cần phải chọn center crop là để ảnh khi crop khuôn mặt sẽ nằm ở chính giữa, vì chúng ta có khung face guide, khi này tâm crop và tâm face guide sẽ trùng nhau, suy ra khuôn mặt user sẽ luôn ở giữa.
- Ở đây chỉ crop mà không scale, mục đích là giữ chất lượng ảnh cho quá trình xử lý của các model AI vì scale sẽ ảnh hưởng rất nhiều đến chất lượng ảnh, điều này đã được chứng minh. Sau các bước này sẽ đến bước encode về base64 với chất lượng ảnh jpeg 85%.

---

- thêm Get employee/{employee_id}
- thêm get employee_log/{employee_id}
- đã kiểm tra được trạng thái của các model hay chưa? (Get health check model)

Các service hiện đang trả về response object với status FAILED thay
vì raise exception. Điều này khiến global exception handler trong main.py ít được
tận dụng.

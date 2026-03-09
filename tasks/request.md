okay, sau khi chạy thì tôi đã thấy kết quả PASSED và các điểm cosine khá cao. Log cho lần run vừa rồi như sau:

```
(.icienv) PS E:\WorkInComany\Mebisoft\src\Internal_Checkin> python -m test_ai
Initializing AI components...
2026-03-09 17:50:08 [INFO] CameraService: Camera opened. Requested: 1280x720, Actual: 1280.0x720.0
2026-03-09 17:50:08 [INFO] CameraService: Camera service started.
Camera started. Verification in progress...
Captured face 1: Liveness=True, Embedding norm=1.0000
Captured face 2: Liveness=True, Embedding norm=1.0000
Captured face 3: Liveness=True, Embedding norm=1.0000
Captured face 4: Liveness=True, Embedding norm=1.0000
Captured face 5: Liveness=True, Embedding norm=1.0000

--- Cosine Similarity Comparison (Frame 1 vs Others) ---
Frame 1 vs Frame 2: Similarity = 0.9881
Frame 1 vs Frame 3: Similarity = 0.9879
Frame 1 vs Frame 4: Similarity = 0.9868
Frame 1 vs Frame 5: Similarity = 0.9834

AI components verification PASSED (Stable embeddings).
2026-03-09 17:50:12 [INFO] CameraService: Camera service stopped.
2026-03-09 17:50:12 [INFO] CameraService: Camera service stopped.
```

Tiếp tục triển khai theo từng phần như đã phân tích trong @todo.md, tiếp tục với phần:

### 6. Recognition & Storage

- [ ] Xây dựng `FaissDB` trong `app/recognition/faiss_db.py`.
- [ ] Quản lý ID Mapping (mapping giữa FAISS index và Employee ID).
- [ ] Triển khai `Matcher` để so khớp và trả về kết quả nhận diện.

---

Note:

1. file @./docs/note.md chứa những lưu ý và những lỗi tôi từng mắc phải cũng như những gợi ý để tránh sai.

2. file @./docs/Skeleton Project.md cho biết tổng quan và hướng dẫn dự án, file @./docs/Flow System.md chứa các hướng dẫn về flow của hệ thống (có thể có sai sót), file @./docs/InsightFace.md chứa các hướng dẫn tham khảo code của InsightFace Repo mà ở đó các mã nguồn cần thiết tôi đã copy về và đặt trong @./app/insightface_utils/.., file @./docs/model_detail.md chứa các input và output của model onnx mà tôi đã dùng https://netron.app/ để xem, file @./docs/scrfd_research.md chứa một số research của tôi về mô hình detect scrfd_500m_bnkps.onnx (có thể có sai sót), có một mô hình scrfd nữa mà tôi mới thêm vào là scrfd_2.5g.onnx (input và output của model cũng được trình bày trong @./docs/model_detail.md).
3. đọc file @./skills/GUIDE.md để tìm skills phù hợp nếu cần.

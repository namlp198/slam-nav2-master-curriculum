<!-- Tách từ CURRICULUM.md -->

## T1 — Kỹ Thuật An Toàn (Safety Engineering)

An toàn được thiết kế bồi đắp liên tục từ Tuần 1, tuyệt đối không phải phần phụ lục gắn thêm vào Tuần 34.

**Các Chủ đề Kỹ thuật Cốt lõi**

- Nhận diện mối nguy và phân tích rủi ro có cấu trúc: **Sổ đăng ký mối nguy (Hazard Log)**, **FMEA** (Phân tích chế độ lỗi và tác động) và khái niệm **STPA** (Phân tích các hành động điều khiển mất an toàn ở cấp hệ thống).
- **Kiến trúc Bảo vệ Đa tầng (Defense-in-Depth Safety Layers):**
  1. *Tầng 0 (Độc lập Phần cứng):* Nút nhấn nấm E-stop cơ khí, rơ-le an toàn / mạch ngắt mô-men an toàn STO (Safe Torque Off), cảm biến quét laser chuẩn an toàn hoặc cản va cơ khí ngắt trực tiếp nguồn động lực **hoàn toàn không đi qua Linux, Docker hay ROS 2**.
  2. *Tầng 1 (Vi điều khiển / Bảo vệ Nội tại của Hãng):* Watchdog phần cứng của driver động cơ / ECU / SDK robot chân, bảo vệ quá dòng và tự ngắt khi góc nghiêng vượt ngưỡng lật.
  3. *Tầng 2 (Motion Command Adapter):* Watchdog kiểm tra độ tươi nhãn thời gian lệnh (`100–200 ms`), kẹp giới hạn động học, phân xử ưu tiên tay cầm thủ công.
  4. *Tầng 3 (Phản xạ Nhận thức Trực tiếp):* `CollisionMonitor` của Nav2 đọc thẳng đám mây điểm / tia đo khoảng cách thô độ trễ thấp.
  5. *Tầng 4 (Lập kế hoạch Chủ động):* Vùng đệm inflation trên costmap, lớp chi phí địa hình 2.5D, vùng cấm/giới hạn tốc độ và Ngân sách Trôi GNSS.
- **Phương trình Vật lý Quãng đường Dừng:**

  $$d_{\text{stop}}(v) = v \cdot (t_{\text{cảm\_biến}} + t_{\text{tính\_toán}} + t_{\text{truyền\_thông}} + t_{\text{cơ\_cấu\_phanh}}) + \frac{v^2}{2 \cdot a_{\text{phanh,xấu\_nhất}}} + d_{\text{dự\_phòng}}$$

  Bắt buộc đo thực nghiệm trên cả sàn khô lẫn sàn nhẵn (`Mode H`) hoặc mô hình hóa với hệ số suy giảm ma sát bảo thủ (`Mode S`), và dùng làm ràng buộc cứng cho vận tốc tối đa cùng tầm nhìn phát hiện chướng ngại âm.
- **Trạng thái nghỉ an toàn đặc thù theo nền tảng:** Đưa vận tốc về 0 + đóng phanh điện từ giữ xe trên dốc (`P-DD`/`P-SS`/`P-AK`/`P-OM`); giữ tư thế đứng giảm chấn có kiểm soát hoặc hạ thân ngồi xuống êm (`P-LG` — lưu ý: ngắt đột ngột nguồn động cơ khi robot 4 chân đang sải bước chạy sẽ gây sập gầm văng xe mất an toàn!).
- **Nhận thức Tiêu chuẩn An toàn Quốc tế liên quan:** ISO 3691-4 (xe tự hành công nghiệp AMR/AGV), ISO 13482 (robot dịch vụ / chăm sóc cá nhân), ISO 12100 (đánh giá rủi ro máy), ISO 13849-1 (mức hiệu năng an toàn PLd/PLe), IEC 61508. *(Lưu ý: Chương trình đào tạo thực hành kỹ nghệ an toàn tốt nhất, không thay thế cho quy trình cấp chứng chỉ an toàn chức năng pháp lý của tổ chức kiểm định độc lập.)*

**Lịch bàn giao An toàn theo Học phần**

| Học phần | Hạng mục Bàn giao Bắt buộc của Mạch T1 |
|---|---|
| **M00** | Khởi tạo `hazard-log.md` (Mã lỗi, mối nguy, mức độ nghiêm trọng, tần suất, trạng thái nghỉ an toàn theo cơ cấu xe) |
| **M03** | Đo/tính $d_{\text{stop}}(v)$; định cỡ các đa giác `CollisionMonitor`; kiểm chứng thời gian ngắt watchdog của Adapter |
| **M04** | Kiểm chứng dừng xe an toàn khi `LocalizationHealthMonitor` báo `LOST` hoặc hết Ngân sách Trôi GNSS |
| **M05** | Bổ sung chứng minh khóa trần tốc độ trước chướng ngại âm ($d_{\text{stop}} < D_{\text{detect}}$), rủi ro lật trên dốc và mối nguy ngoài trời |
| **M06** | Thực thi kiểm chứng tiêm 6 loại lỗi; đo thời gian phản ứng mạch E-stop phần cứng (`CAP-015`) |
| **M07** | Tổng hợp **Hồ sơ An toàn (Safety Case Summary)** đảm bảo không còn mối nguy Nghiêm trọng/Cao nào chưa được xử lý |

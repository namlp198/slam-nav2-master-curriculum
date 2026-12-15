# Kiến trúc logic capstone

## 7.1 Lựa chọn nền tảng

Người học chọn một Platform Profile cho capstone. Các cấu hình tham chiếu:

| Thành phần | Tham chiếu A: bánh / xích | Tham chiếu B: robot chân |
|---|---|---|
| Chuyển động | P-DD hoặc P-SS (chấp nhận cả P-AK và P-OM) | P-LG (quadruped) |
| Máy tính điều hướng chính | Lớp Jetson Orin NX hoặc x86 | Lớp Jetson Orin Nano Super / Orin NX |
| Hệ điều hành / middleware | Ubuntu 22.04 + ROS 2 Humble (hoặc 24.04 + Jazzy) | như nhau |
| LiDAR 3D | Livox Mid-360 hoặc tương đương | Livox Mid-360 hoặc tương đương |
| Camera độ sâu | Tùy chọn (RGB-D hoặc stereo) | Intel RealSense D435i hoặc tương đương |
| IMU | IMU riêng hoặc IMU tích hợp LiDAR | IMU của robot và/hoặc IMU riêng |
| Odometry | Encoder bánh/xích | Odometry chân / ước lượng trạng thái của nhà sản xuất |
| Định vị toàn cục | GNSS/RTK (khuyến nghị hai anten để lấy heading) | GNSS/RTK |
| Giao diện chuyển động | Bộ điều khiển động cơ / ECU xe qua CAN hoặc serial | API locomotion của nhà sản xuất |
| An toàn | E-stop phần cứng; bumper hoặc scanner an toàn nếu cần | E-stop phần cứng; dừng bảo vệ của nhà sản xuất |
| Trực quan hóa | RViz2, Foxglove và Robot Mission Control | như nhau |

Đây là các cấu hình tham chiếu, không phải danh mục vật tư bắt buộc. Xác nhận ngân sách tính toán (T2) phù hợp với cảm biến và thuật toán đã chọn.

## 7.2 Kiến trúc logic

```text
+------------------------------------------------------+
|                 Robot Mission Control                |
|     Bản đồ / Tư thế robot / Nhiệm vụ / Telemetry     |
+---------------------------+--------------------------+
                            |
                  Mission & Telemetry API
                            |
+---------------------------v--------------------------+
|                 Quản lý nhiệm vụ                     |
| Waypoint / Vòng lặp / Dừng / Tiếp tục / Về home / Pin|
+---------------------------+--------------------------+
                            |
+---------------------------v--------------------------+
|                 Lớp điều hướng                       |
|  Nav2 Planner / Controller / Costmap / BT /          |
|  Lớp địa hình / Collision Monitor                    |
+---------------------------+--------------------------+
                            |
                  Motion Command Adapter
                            |
+---------------------------v--------------------------+
|              Giao diện chuyển động robot             |
|  Driver động cơ | ECU xe | API locomotion robot chân |
|  Giới hạn / Chế độ / Watchdog                        |
+---------------------------+--------------------------+
                            |
+---------------------------v--------------------------+
|                    Phần cứng robot                   |
|  Động cơ / Bánh / Xích / Chân / Hệ thống an toàn     |
+------------------------------------------------------+

Cảm biến:
  LiDAR 3D ---------------+
  Camera / Độ sâu --------+
  IMU --------------------+--> Cảm nhận / SLAM / Định vị ---> Điều hướng
  Odometry bánh/xích/chân -+
  GNSS / RTK -------------+

Chuỗi an toàn độc lập:
  E-stop phần cứng / Cảm biến an toàn ---> Nguồn động cơ / Dừng bảo vệ (bỏ qua ROS)
```

## 7.3 Các lớp chức năng

### Lớp A — Cảm biến và cảm nhận

- Thu nhận dữ liệu LiDAR, camera, IMU, odometry và GNSS.
- Kiểm tra timestamp, frame ID và độ mới của dữ liệu.
- Áp dụng extrinsic và tự lọc.
- Phát hiện chướng ngại dương và âm; ước lượng hình học địa hình.
- Xuất bản chẩn đoán và sức khỏe cảm biến.

### Lớp B — Lập bản đồ và định vị

- Xây dựng, nạp, quản lý phiên bản và geo-reference bản đồ.
- Ước lượng chuyển động cục bộ liên tục (odometry nền tảng + IMU + LIO).
- Ước lượng tư thế toàn cục (định vị theo bản đồ và/hoặc GNSS).
- Áp dụng chính sách chất lượng GNSS và ngân sách trôi.
- Xử lý chuyển tiếp trong/ngoài nhà.
- Phát hiện định vị suy giảm; duy trì quyền sở hữu TF nhất quán.

### Lớp C — Điều hướng

- Lập đường đi toàn cục phù hợp động học của nền tảng.
- Sinh lệnh chuyển động cục bộ trong giới hạn.
- Tránh chướng ngại và địa hình không đi được.
- Áp dụng ràng buộc tốc độ và an toàn.
- Xử lý đường bị chặn và phục hồi bằng hành vi phù hợp nền tảng.

### Lớp D — Giao diện chuyển động

- Chuyển ý định điều hướng thành lệnh riêng của robot.
- Áp dụng giới hạn động học, động lực học và chế độ (dáng đi, chế độ lái).
- Xử lý timeout lệnh và yêu cầu dừng.
- Báo cáo trạng thái chuyển động và lỗi.

### Lớp E — Quản lý nhiệm vụ

- Lưu và kiểm tra hợp lệ nhiệm vụ.
- Thực thi nhiệm vụ vòng lặp; tạm dừng, tiếp tục, hủy và quay về.
- Quản lý dự trữ pin.
- Báo cáo tiến độ và lý do thất bại; phối hợp với giao diện người vận hành.

### Lớp S — An toàn độc lập

- E-stop phần cứng và cảm biến an toàn hoạt động không cần ROS.
- Watchdog giữa các lớp.

## 7.4 Quy tắc kiến trúc then chốt: tách ước lượng toàn cục và cục bộ

Một robot ngoài trời vững chắc không được phụ thuộc hoàn toàn vào RTK Fixed cho mọi chuyển động. Kiến trúc tách:

- **Tham chiếu toàn cục:** vị trí GNSS/RTK, bản đồ đã geo-reference và tuyến toàn cục.
- **Ước lượng cục bộ liên tục:** odometry nền tảng, IMU và LiDAR/visual odometry.
- **Cảm nhận chướng ngại cục bộ:** LiDAR và camera.
- **Thực thi chuyển động:** giao diện chuyển động của robot và bộ điều khiển mức thấp.

Khi chất lượng toàn cục suy giảm, hệ thống áp dụng chính sách chất lượng GNSS (M04, mục 4.5): có thể tiếp tục trong ngân sách trôi, giảm tốc, dừng ở điểm an toàn, hoặc yêu cầu người vận hành can thiệp. Tuyệt đối không được âm thầm coi một vị trí toàn cục không đáng tin là chính xác.

<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

## M00 — Toán, Robotics và ROS 2 nền tảng

**Thời lượng:** 3 tuần

### Mục tiêu học tập

- Làm việc tự tin với vector, ma trận, phép quay và biến đổi đồng nhất.
- Hiểu hệ tọa độ, quy ước frame và biến đổi vật rắn.
- Mô hình hóa chuyển động của lớp robot của mình và hiểu sai số odometry.
- Dùng công cụ ROS 2 để kiểm tra dữ liệu cảm biến, timestamp và hệ tọa độ.

### Chủ đề

#### 0.1 Đại số tuyến tính

- Vector, ma trận, nhân ma trận, chuyển vị, nghịch đảo, định thức, hạng.
- Trị riêng và vector riêng; ma trận xác định dương (bán xác định).
- Tính trực giao và ma trận quay.
- Bài toán bình phương tối thiểu và phương trình chuẩn.
- Phân rã QR, Cholesky và Singular Value Decomposition (SVD).
- Ma trận thưa (giới thiệu cho M01).

#### 0.2 Hình học 3D và nhóm Lie (giới thiệu)

- Tọa độ Descartes và tọa độ đồng nhất.
- Ma trận quay, góc Euler (và gimbal lock), trục-góc và quaternion.
- SO(2), SE(2), SO(3) và SE(3).
- Ánh xạ mũ và logarit; không gian tiếp tuyến và nhiễu nhỏ (đào sâu ở M01).
- Hợp thành và nghịch đảo frame; biến đổi điểm giữa các frame cảm biến, robot và thế giới.

#### 0.3 Xác suất và ước lượng

- Biến ngẫu nhiên, phân phối xác suất, phân phối Gauss và covariance.
- Quy tắc Bayes và xác suất có điều kiện.
- Nhiễu đo lường và nhiễu quá trình.
- Ước lượng hợp lý cực đại (ML) và hậu nghiệm cực đại (MAP).
- Lan truyền bất định qua hàm tuyến tính và phi tuyến.

#### 0.4 Mô hình chuyển động robot

- Động học bánh vi sai.
- Động học skid-steer và sự dịch chuyển tâm quay tức thời do trượt.
- Mô hình Ackermann (bicycle) và bán kính quay tối thiểu.
- Động học mecanum và bánh omni.
- Robot chân xem như đế holonomic phẳng: lệnh vận tốc thân, chế độ dáng đi và vai trò của bộ điều khiển locomotion.
- Odometry và dead reckoning; sai số hệ thống và sai số ngẫu nhiên.
- Mô hình covariance của odometry cho từng lớp.

#### 0.5 Quy ước frame

- REP-103 (đơn vị và quy ước tọa độ) và REP-105 (các frame `earth`, `map`, `odom`, `base_link`).
- REP-145 (quy ước cảm biến IMU).
- ENU và NED.

#### 0.6 Nền tảng ROS 2

- Node, topic, service, action và parameter.
- Profile QoS và các lỗi lệch QoS phổ biến.
- Thời gian: thời gian hệ thống, thời gian ROS, thời gian mô phỏng.
- TF2 và cây biến đổi; biến đổi tĩnh và động.
- `sensor_msgs`, `geometry_msgs`, `nav_msgs`.
- `rosbag2`, RViz2 và công cụ dòng lệnh.
- URDF/xacro và `robot_state_publisher`.

### Lab thực hành

- **LAB-00-01:** Cài đặt các phép biến đổi tọa độ 2D và 3D (C++ với Eigen) kèm unit test.
- **LAB-00-02:** Chuyển đổi giữa góc Euler, quaternion và ma trận quay; minh họa gimbal lock.
- **LAB-00-03 [P]:** Cài đặt bộ tích phân dead-reckoning cho Platform Profile của bạn và so sánh với một lớp khác (ví dụ vi sai so với Ackermann).
- **LAB-00-04 [P]:** Viết URDF/xacro của robot với đầy đủ frame cảm biến; xây dựng và trực quan hóa cây TF.
- **LAB-00-05:** Ghi và phát lại các topic IMU, odometry và point cloud.
- **LAB-00-06:** Kiểm tra timestamp, frame ID, QoS và tần số message; phát hiện lỗi lệch QoS và lệch timestamp được cố ý chèn vào.

### Sản phẩm bàn giao

- Phiếu Platform Profile (Mục 2.2), phiên bản 1.
- Tài liệu tham chiếu hệ tọa độ của robot.
- Một package ROS 2 phát và hiển thị mô hình robot.
- Một dataset cảm biến đã ghi kèm báo cáo phân tích ngắn (tần số, độ trễ, frame ID).

### Hoạt động track

- **T1:** Bắt đầu sổ mối nguy với các mối nguy cơ bản của robot (va chạm, rơi, kẹp, pin).
- **T4:** Milestone capstone CM0.

### Đánh giá

Người học phải tính được, bằng tay và bằng mã, biến đổi từ frame cảm biến bất kỳ sang frame base, và giải thích các nguồn sai số odometry chính của lớp robot mình.

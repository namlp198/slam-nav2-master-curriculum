<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

## M01 — Toán SLAM và ước lượng trạng thái

**Thời lượng:** 4 tuần

### Mục tiêu học tập

- Hiểu bài toán SLAM và vì sao nó khó.
- Hiểu các phương pháp lọc và làm mượt cùng các giả định của chúng.
- Ước lượng đúng trên manifold (SO(3), SE(3)).
- Hiểu toán nền của các hệ LiDAR-inertial và visual-inertial hiện đại.
- Kiểm tra bộ ước lượng có nhất quán thống kê hay không.

### Chủ đề

#### 1.1 Phát biểu bài toán SLAM

- Tư thế robot và bản đồ là các biến chưa biết.
- Mô hình chuyển động và mô hình quan sát.
- SLAM trực tuyến so với full SLAM.
- Lọc so với làm mượt.
- Khả quan sát, các hướng không quan sát được và sự tăng bất định.
- Liên kết dữ liệu (data association).

#### 1.2 Lọc Bayes

- Bộ lọc Bayes: dự đoán và hiệu chỉnh.
- Kalman filter và Extended Kalman Filter (EKF).
- **Error-State Kalman Filter (ESKF)** và lý do nó được ưa chuộng cho hệ dùng IMU.
- **Iterated EKF (IEKF)** như trong họ FAST-LIO.
- Unscented Kalman Filter (UKF).
- Particle filter và Monte Carlo Localization (MCL/AMCL).
- Gating: khoảng cách Mahalanobis và kiểm định chi-bình-phương.

#### 1.3 Ước lượng trên manifold

- Nhóm Lie và đại số Lie cho SO(3) và SE(3).
- Nhiễu trái và phải cùng các Jacobian.
- Retraction và hình thức "boxplus/boxminus".
- Biểu diễn covariance trên manifold.

#### 1.4 Factor graph và bình phương tối thiểu phi tuyến

- Biểu diễn factor graph.
- Gauss-Newton và Levenberg-Marquardt.
- Tính thưa, ma trận thông tin và thứ tự biến.
- Làm mượt tăng dần (khái niệm iSAM2).
- Marginalization và bộ ước lượng cửa sổ trượt.
- Hàm mất mát robust (Huber, Cauchy) và loại ngoại lai.

#### 1.5 Mô hình IMU và preintegration

- Mô hình con quay và gia tốc kế, bias và mật độ nhiễu.
- Allan variance (khái niệm).
- IMU preintegration giữa các keyframe.

#### 1.6 SLAM dựa trên đồ thị

- Pose graph: nút, ràng buộc tư thế tương đối, loop closure.
- Tối ưu đồ thị và chế độ lỗi (loop closure sai).
- Ràng buộc chuyển đổi được (switchable constraints) và back end robust (khái niệm).

#### 1.7 Scan matching

- ICP point-to-point, point-to-plane và Generalized ICP.
- Normal Distributions Transform (NDT).
- Correlative scan matching (dùng trong SLAM 2D).
- Tìm tương ứng bằng KD-tree và voxel hashing.
- Hội tụ, cực tiểu cục bộ và suy biến hình học (hành lang, đồng trống, đường hầm).

#### 1.8 Biểu diễn bản đồ

- Occupancy grid và cập nhật log-odds.
- Voxel grid, point cloud, bản đồ đặc trưng.
- Bản đồ độ cao 2.5D.
- OctoMap và các biểu diễn thể tích; TSDF/ESDF (khái niệm).

#### 1.9 Tính nhất quán của bộ ước lượng

- NEES (normalized estimation error squared) và NIS (normalized innovation squared).
- Covariance quá tự tin so với thiếu tự tin và hậu quả với fusion và gating.

### Lab thực hành

- **LAB-01-01:** Cài đặt cập nhật occupancy grid 2D bằng log-odds.
- **LAB-01-02:** Cài đặt bộ lọc Bayes 1D/2D và particle filter.
- **LAB-01-03:** Cài đặt EKF và ESKF cho fusion IMU + vị trí trên dữ liệu tổng hợp; so sánh bằng NEES/NIS.
- **LAB-01-04:** Cài đặt ICP point-to-point và point-to-plane; đo sai số căn chỉnh và chỉ ra một trường hợp suy biến.
- **LAB-01-05:** Xây dựng và tối ưu pose graph 2D (Ceres hoặc GTSAM); chèn một loop closure sai và cho thấy tác dụng của hàm mất mát robust.
- **LAB-01-06:** So sánh độ trôi chỉ dùng odometry với kết quả đã hiệu chỉnh bằng loop closure, dùng ATE.
- **LAB-01-07 ☆:** Cài đặt IMU preintegration và kiểm chứng với tích phân trực tiếp.

### Sản phẩm bàn giao

- Báo cáo kỹ thuật giải thích kiến trúc SLAM được chọn và các giả định của nó.
- Một bản cài đặt scan matching nhỏ kèm test.
- Hình ảnh hóa tối ưu pose graph trước và sau loop closure, kèm thí nghiệm closure sai.
- Phân tích nhất quán (đồ thị NEES/NIS) của một bộ lọc.

### Hoạt động track

- **T4:** Milestone capstone CM1.

### Đánh giá

Người học phải giải thích vì sao hệ SLAM có thể tạo bản đồ trông hợp lý nhưng vẫn có sai số định vị hoặc nhất quán bản đồ đáng kể, và cho thấy NEES/NIS sẽ lộ ra một bộ ước lượng quá tự tin như thế nào.

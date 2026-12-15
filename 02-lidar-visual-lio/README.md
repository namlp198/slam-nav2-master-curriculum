<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

## M02 — LiDAR, Visual và LiDAR-Inertial SLAM

**Thời lượng:** 5 tuần

### Mục tiêu học tập

- Hiểu mô hình đo của LiDAR, camera và IMU.
- Hiểu các hướng tiếp cận chính của SLAM LiDAR, visual và LiDAR-inertial.
- Bring-up cảm biến thật từ sớm và tích hợp vào pipeline ROS 2.
- Tính đến ảnh hưởng của thân robot và chuyển động lên dữ liệu cảm biến.
- Đánh giá chất lượng bản đồ và odometry bằng chỉ số chuẩn trên dataset công khai và dataset riêng.

### Chủ đề

#### 2.1 Cơ bản về LiDAR

- Đo thời gian bay; kiểu quét cơ khí, trạng thái rắn và không lặp lại.
- Tầm, độ phân giải góc, trường nhìn, tốc độ quét, tầm tối thiểu và vùng mù.
- LiDAR 2D so với 3D.
- Cấu trúc point cloud, timestamp từng điểm và metadata.
- Méo do chuyển động và deskewing.
- Hiệu chuẩn extrinsic và hiệu chuẩn thời gian.
- Ảnh hưởng của mưa, bụi, sương mù, kính, bề mặt đen và thực vật.

#### 2.2 Ảnh hưởng của nền tảng lên cảm biến

- Lắp cảm biến: chiều cao, độ nghiêng, trường nhìn bị thân robot che, đi dây, cách ly rung.
- Chuyển động thân: pitch và roll khi tăng/giảm tốc (bánh), rung xích (xích), dao động theo dáng đi (robot chân).
- Extrinsic tĩnh so với động (ví dụ tư thế thân robot chân, hệ treo).
- Tự lọc: loại bỏ các điểm chạm vào chính robot.

#### 2.3 Visual SLAM

- Mô hình camera pinhole và fisheye; hiệu chuẩn intrinsic và extrinsic.
- Phát hiện, mô tả và ghép đặc trưng; loại ngoại lai bằng RANSAC.
- Visual odometry: phương pháp dựa đặc trưng so với trực tiếp.
- Mơ hồ tỉ lệ của camera đơn; độ sâu stereo và RGB-D.
- Visual-inertial odometry (khái niệm).
- Giới hạn của cảm biến stereo/RGB-D chủ động ngoài trời (ánh nắng, tầm).

#### 2.4 LiDAR SLAM

- Đăng ký scan-to-scan và scan-to-map.
- LiDAR odometry dựa đặc trưng (cạnh/mặt phẳng) so với đăng ký điểm trực tiếp.
- Loop closure, nhận dạng địa điểm (ví dụ Scan Context) và tối ưu toàn cục.
- Lập bản đồ trong môi trường có cấu trúc và không có cấu trúc.

#### 2.5 LiDAR-inertial odometry (LIO)

- LIO ghép chặt so với ghép lỏng.
- IMU preintegration và deskewing dựa IMU.
- Lọc trạng thái sai số lặp (họ FAST-LIO2) so với làm mượt factor graph (họ LIO-SAM).
- Hiệu chuẩn extrinsic và thời gian LiDAR-IMU.
- Đồng bộ thời gian (đồng bộ phần cứng, PTP, gán timestamp phần mềm).
- Chuyển động suy biến và hình học suy biến; phát hiện bằng ma trận Hessian/thông tin.

#### 2.6 Phương pháp đánh giá (cùng T3)

- Absolute Trajectory Error (ATE) và Relative Pose Error (RPE).
- Căn chỉnh quỹ đạo (SE(3), Sim(3)) và các bẫy.
- Chất lượng bản đồ: khoảng cách cloud-to-cloud, độ dày tường, nhất quán loop closure.
- Chỉ số thời gian chạy: độ trễ, CPU/GPU, bộ nhớ.
- Công cụ: `evo`.

#### 2.7 Các hệ thống tham chiếu cần nghiên cứu

| Hệ thống | Loại | Ghi chú tình trạng |
|---|---|---|
| SLAM Toolbox | SLAM đồ thị LiDAR 2D | Lõi; ROS 2 native |
| Cartographer | SLAM đồ thị LiDAR 2D/3D | Mở rộng ☆; kiểm tra tình trạng bảo trì |
| RTAB-Map | SLAM đồ thị RGB-D/stereo/LiDAR | Mở rộng ☆ |
| FAST-LIO2 | LIO ghép chặt (IEKF) | Lõi; dùng bản port ROS 2, xác minh nhánh |
| LIO-SAM | LIO factor graph (GTSAM) | Lõi để nghiên cứu; nhánh ROS 2, xác minh |
| KISS-ICP | LiDAR odometry thuần LiDAR | Lõi làm baseline đơn giản |
| ORB-SLAM3 | Visual / visual-inertial | Mở rộng ☆; wrapper ROS 2 do cộng đồng duy trì |
| Point-LIO, DLIO, GLIM, FAST-LIVO2 | Biến thể LIO / LIVO hiện đại | Mở rộng ☆ |

Nghiên cứu kiến trúc, đầu vào, đầu ra, giả định, phụ thuộc và chế độ lỗi của từng hệ thống. Đừng giả định mọi package đều phù hợp với mọi cảm biến hay bản phân phối ROS 2; ghi lại chính xác repository, nhánh và commit đã dùng.

### Lab thực hành

- **LAB-02-01:** Kiểm tra và trực quan hóa point cloud LiDAR 3D, gồm timestamp từng điểm.
- **LAB-02-02:** Hiệu chuẩn camera và kiểm chứng sai số tái chiếu.
- **LAB-02-03:** Chạy SLAM Toolbox trên dataset 2D và lưu bản đồ.
- **LAB-02-04:** Chạy FAST-LIO2 và KISS-ICP trên dataset công khai có ground truth (ví dụ một chuỗi trong Newer College, Hilti SLAM Challenge hoặc dataset khác có loại cảm biến của bạn); tính ATE/RPE bằng `evo`.
- **LAB-02-05 [P]:** Bring-up driver LiDAR và IMU của riêng bạn (T2), hiệu chuẩn extrinsic LiDAR-IMU và kiểm tra đồng bộ thời gian.
- **LAB-02-06 [P]:** Ghi dataset trên robot của bạn; chạy ít nhất hai thuật toán và so sánh bằng chỉ số lặp lại được.
- **LAB-02-07 [P]:** Kiểm tra lập bản đồ với nhiễu loạn đặc thù nền tảng: phanh và quay gấp (bánh), quay tại chỗ (skid-steer), đổi dáng đi (robot chân), bị che một phần và tự chạm.
- **LAB-02-08 ☆:** Phát hiện suy biến hình học trong hành lang hoặc đồng trống từ Hessian của bài toán tối ưu.

### Sản phẩm bàn giao

- Báo cáo hiệu chuẩn cảm biến (intrinsic, extrinsic, lệch thời gian, phương pháp và phần dư).
- Cấu hình launch SLAM tái lập được, ghim phiên bản.
- Báo cáo so sánh odometry và lập bản đồ với ATE/RPE và số liệu thời gian chạy.
- Cấu hình TF cảm biến-sang-base có tài liệu, kèm lý do lắp đặt và vùng mù.

### Hoạt động track

- **T2:** Driver cảm biến chạy trên máy tính đích; đo CPU/GPU/bộ nhớ lần đầu.
- **T3:** Bắt đầu danh mục dataset; chọn phương pháp ground truth.
- **T4:** Milestone capstone CM2.

### Đánh giá

Người học phải chẩn đoán được việc lập bản đồ kém chủ yếu do cấu hình cảm biến, vị trí lắp, hiệu chuẩn, thời gian, méo chuyển động, rung nền tảng, suy biến môi trường hay tham số thuật toán, và chứng minh chẩn đoán bằng dữ liệu.

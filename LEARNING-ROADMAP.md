# Lộ trình học 36 tuần (tăng tốc: 32 tuần)

| Học phần | Chủ đề | Thời lượng chuẩn | Tuần (36w) | Lộ trình tăng tốc (32w) |
|---|---|---:|---|---|
| **M00** | Toán học, Cơ sở Robotics và Nền tảng ROS 2 | 4 tuần | 1–4 | 2 tuần (1–2) |
| **M01** | Toán học cho SLAM và Ước lượng Trạng thái | 4 tuần | 5–8 | 4 tuần (3–6) |
| **M02** | LiDAR SLAM, Visual SLAM và LiDAR-Inertial Odometry (LIO) | 5 tuần | 9–13 | 5 tuần (7–11) |
| **M03** | Kiến trúc ROS 2 Nav2 và Thích nghi Nền tảng Robot | 5 tuần | 14–18 | 5 tuần (12–16) |
| **M04** | Định vị, Hợp nhất Cảm biến và GNSS/RTK | 5 tuần | 19–23 | 4 tuần (17–20) |
| **M05** | Điều hướng Nâng cao: Địa hình 2.5D, Ngoài trời và Quản lý Nhiệm vụ | 5 tuần | 24–28 | 5 tuần (21–25) |
| **M06** | Tích hợp Hệ thống, Hiệu năng Thời gian thực và Độ tin cậy | 5 tuần | 29–33 | 4 tuần (26–29) |
| **M07** | Phát triển Sản phẩm Robot Tự hành Đa nền tảng | 3 tuần | 34–36 | 3 tuần (30–32) |
| **Tổng cộng** | | **36 tuần** | **1–36** | **32 tuần** |

## Nhịp học mỗi tuần (15–18 giờ)

| Hoạt động | Tỉ lệ |
|---|---:|
| Lý thuyết và toán học | 20% |
| Đọc tài liệu và lần mã nguồn | 15% |
| Lập trình và tích hợp (lab → dự án) | 40% |
| Kiểm thử, tiêm lỗi và đo lường | 20% |
| Ghi chép, ADR, sổ mối nguy | 5% |

## Quy trình cho mỗi chủ đề

1. Đọc tài liệu chính thức.
2. Vẽ kiến trúc và luồng dữ liệu.
3. Chạy bản tham chiếu trên dataset công khai.
4. Xem mã nguồn (dùng `templates/source-analysis-template.md`).
5. Tự tái hiện một phần nhỏ.
6. Chạy trên Platform Profile của bạn.
7. Kiểm thử trường hợp bình thường và lỗi.
8. Ghi số đo và kết luận vào `reports/`.

## Danh sách kiểm tra theo tuần

Sao chép bảng này vào `reports/progress.md` và đánh dấu khi xong.

| Tuần (36) | Module | Việc chính | Xong |
|---|---|---|---|
| 1–4 | M00 | Platform Profile v1 + Mode H/S, URDF, cây TF, bag MCAP đầu tiên (CM0) | ☐ |
| 5–8 | M01 | Bộ lọc, ICP, pose graph, NEES/NIS (CM1) | ☐ |
| 9–13 | M02 | Driver cảm biến, LIO, ATE/RPE (CM2) | ☐ |
| 14–18 | M03 | Nav2 (`TwistStamped`), adapter, quãng đường dừng (CM3) | ☐ |
| 19–23 | M04 | Fusion, chính sách GNSS, ngân sách trôi, trong/ngoài nhà (CM4) | ☐ |
| 24–28 | M05 | Lớp địa hình, chướng ngại âm, mission FSM (CM5) | ☐ |
| 29–33 | M06 | Triển khai, chẩn đoán, tiêm 6 lỗi, CI (CM6) | ☐ |
| 34–36 | M07 | API, UI, nghiệm thu (CM7, CM8) | ☐ |

## Dự án tổng hợp (đóng gói từ lab)

| Mã DA | Tên Dự án Tổng hợp | Đóng gói từ các Lab | Sản phẩm Kỹ thuật Cốt lõi | Học phần |
|---|---|---|---|---|
| **P01** | Bộ công cụ Biến đổi Tọa độ & Động học | `LAB-00-01..03` | Thư viện C++17 Eigen `SE(3)`/quaternion/hiệp phương sai + so sánh dead-reckoning kèm `gtest` | M00 |
| **P02** | Mô hình Robot ROS 2 & Bộ Kiểm tra Cảm biến | `LAB-00-04..06` | Gói `xacro`/URDF mô-đun hóa, kiểm chứng cây TF, quy trình MCAP & công cụ bắt lỗi QoS/timestamp | M00 |
| **P03** | Bộ công cụ Ước lượng Trạng thái & Đồ thị Tư thế | `LAB-01-01..03, 05, 06` | Bản đồ lưới log-odds, MCL, ESKF trên đa tạp có chứng minh NEES/NIS, và đồ thị tư thế bền vững GTSAM/Ceres | M01 |
| **P04** | Benchmark Đăng ký Đám mây điểm | `LAB-01-04`, `LAB-02-04` | ICP tự cài đặt + bộ phân tích suy biến Hessian + báo cáo đối sánh `KISS-ICP` vs. `FAST-LIO2` bằng `evo` | M01–M02 |
| **P05** | Dây chuyền Lập bản đồ LiDAR-Quán tính Tái lập được | `LAB-02-01, 05..07` | Pipeline 3D LIO đã hiệu chuẩn, lọc tự thân, khử méo trên hồ sơ xe mục tiêu kèm báo cáo ATE/RPE đa lượt chạy | M02 |
| **P06** | Ngăn xếp Nav2 Thích nghi Nền tảng & Benchmark | `LAB-03-02, 04..08` | Cấu hình Nav2 `TwistStamped` chuẩn hóa, nút/cây BT tùy chỉnh, và nghiên cứu thực nghiệm 2×2 Planner×Controller | M03 |
| **P07** | Bộ chuyển đổi Lệnh chuyển động (Motion Adapter) | `LAB-03-09` | Cổng cầu nối độc lập ROS 2 → cơ cấu chấp hành thực thi động học, chế độ vận hành, phân xử quyền & ngắt watchdog | M03 |
| **P08** | Hệ thống Định vị & Hợp nhất Đa cảm biến | `LAB-04-01..06` | Odometry nền tảng đã hiệu chuẩn + IMU + định vị bản đồ 3D/2D + hợp nhất GNSS ENU có bù cánh tay đòn | M04 |
| **P09** | Xử lý Suy giảm GNSS & Chuyển tiếp Trong/Ngoài trời | `LAB-04-07..09`, `LAB-05-06` | Node Chính sách Chất lượng `G0–G3`, thực thi Ngân sách Trôi toán học, lọc nhảy tọa độ & bàn giao qua cửa tòa nhà | M04–M05 |
| **P10** | Lớp Costmap Địa hình 2.5D & Chướng ngại âm | `LAB-05-02..05` | Pipeline `grid_map` + plugin C++ `TraversabilityLayer` + phát hiện hố sụt & chứng minh khóa tốc độ an toàn | M05 |
| **P11** | Bộ thực thi Nhiệm vụ Bền vững | `LAB-05-07` (+ `08 ☆`) | Máy trạng thái nhiệm vụ chuỗi điểm/lặp vòng lưu bền qua sự cố (`Pause`/`Resume`/`Cancel`/`RTH`) + ma trận phục hồi | M05 |
| **P12** | Triển khai Sản phẩm, Chẩn đoán & Hồi quy CI | `LAB-06-01..07` | Dịch vụ `systemd`/Docker, benchmark gom node nội tiến trình, hộp đen MCAP, biên bản tiêm lỗi & cổng CI rosbag | M06 |
| **P13** | Sản phẩm Điều hành Nhiệm vụ Đa nền tảng | `LAB-07-01..06` | Mission/Telemetry API có phiên bản, bộ kiểm tra hợp lệ trước chạy & giao diện UI kiểm chứng trên **hai Hồ sơ Nền tảng** | M07 |

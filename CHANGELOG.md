# Nhật ký thay đổi

## 1.2 — 2026-12-16

Cập nhật giáo trình theo khung v1.2 (mã lab giữ nguyên).

- `CURRICULUM.md`: nền tảng mặc định **Ubuntu 24.04 + ROS 2 Jazzy**; 36 tuần (tăng tốc 32); **Mode H / Mode S**; dự án P01–P13 gắn với lab; bảng gói ROS 2, địa hình ngữ nghĩa ☆; giá trị tham chiếu cho `<TBD>`; an toàn 10% có điều kiện chặn.
- Đính chính so với bản thảo v1.2: `TwistStamped` trên Jazzy không mặc định; `rmw_zenoh` Tier-1 và `Route Server` từ Kilted; công thức hình học chướng ngại âm; tầm phát hiện mẫu.
- `env/`: mặc định Ubuntu 24.04 (Humble vẫn hỗ trợ); `evo` cài trong venv (PEP 668).
- M03: LAB-03-01/02 và bài 3.5 dùng Gazebo Harmonic; ghi chú `TwistStamped` và BehaviorTree.CPP v4.
- Ngân sách trôi có hệ số an toàn `γ` (mặc định 1.5): bài 4.5, 5.6, LAB-04-07, LAB-05-06 và mã/test liên quan.
- LAB-04-09 chuyển thành lab lõi. Cập nhật khung M06/M07, track, capstone, mẫu, hồ sơ nền tảng; thêm `datasets/catalogue.yaml`, `tracks/t2-hardware-compute/compute-budget.md`.
- `tools/build_repo.py` không còn ghi đè các tệp duy trì bằng tay (README, CHANGELOG, roadmap, `.gitignore`, platform, templates…).
- Chưa chạy thử: cài đặt `env/` trên Jazzy và các bước ROS 2/Gazebo trong lab.

## 1.1.9 — 2026-12-16
- M05: viết đầy đủ 7 bài học (5.1–5.7: chướng ngại động và giới hạn tốc độ từ quãng dừng, biểu diễn địa hình 2.5D, chướng ngại âm và bề mặt khó, nối địa hình với Nav2, khả năng vượt địa hình theo lớp chuyển động, điều hướng ngoài trời và ngân sách trôi, thực thi nhiệm vụ và nhiệm vụ nhận biết pin) và 8 lab (LAB-05-01..08). Mã nền Python (chỉ thư viện chuẩn) kèm test và lời giải tham khảo: theo dõi chướng ngại/TTC/giới hạn tốc độ (23 test), bản đồ độ cao và phân đoạn mặt đất (16), chi phí vượt địa hình theo profile (18), phát hiện chướng ngại âm (15), chính sách suy giảm GNSS đầu-cuối (13), máy trạng thái nhiệm vụ có lưu/khôi phục (20), nhiệm vụ nhận biết pin và docking (15). LAB-05-04 là lab C++/Nav2 không có mã nền. Phần ROS 2/Nav2/cảm biến/robot thật chưa được tác giả chạy thử; giá trị giới hạn địa hình và hệ số pin là ví dụ phải hiệu chuẩn.

## 1.1.8 — 2026-12-16
- M04: viết đầy đủ 8 bài học (4.1–4.8: định vị toàn cục/cục bộ và AMCL/NDT, odometry và hiệu chuẩn UMBmark, fusion IMU–odometry với EKF và Mahalanobis, GNSS/RTK và chuyển tọa độ, chính sách chất lượng GNSS và ngân sách trôi, kiến trúc đa cảm biến và giám sát sức khỏe, chuyển giao trong/ngoài nhà và geo-reference, quản lý bản đồ dài hạn) và 9 lab (LAB-04-01..09). Mã nền Python (chỉ thư viện chuẩn) kèm test và lời giải tham khảo: hiệu chuẩn odometry (15 test), EKF phẳng có gating (13), MCL (14), geodesy WGS84/ENU/UTM (24), ước lượng `map→odom` và chính sách nhảy (10), kiểm toán TF (11), chính sách GNSS và ngân sách trôi (11), giám sát sức khỏe (8), chuyển giao trong/ngoài nhà (11). Phần ROS 2/GNSS/robot thật chưa được tác giả chạy thử.

## 1.1.7 — 2026-12-16
- M03: viết đầy đủ 9 lab (LAB-03-01..09). Mã nền Python (chỉ thư viện chuẩn) cho LAB-03-04 (costmap/inflation/footprint, 23 test), LAB-03-05 (bộ đo planner/controller, Wilson, mô phỏng bám đường có trễ, 23 test), LAB-03-06 (động cơ behavior tree và cây Nav2 mặc định, 27 test), LAB-03-07 (Collision Monitor và vùng dừng từ quãng dừng, 23 test), LAB-03-09 (Motion Command Adapter, 33 test), kèm lời giải tham khảo và dòng kiểm tra trong `check-labs.sh`. Các lab 03-01/02/03/08 và phần ROS/Nav2/phần cứng chưa được tác giả chạy thử.

## 1.1.6 — 2026-12-16
- M03: viết đầy đủ 8 bài học (3.1–3.8): kiến trúc server và lifecycle của Nav2, costmap (công thức inflation, footprint, marking/clearing, filter), lập kế hoạch toàn cục (A*, Smac 2D/Hybrid-A*/Lattice, khả thi động học, smoother), điều khiển cục bộ (Pure Pursuit/RPP, DWB, MPPI, Rotation Shim, goal/progress checker), quy trình ghép Nav2 với nền tảng và đánh giá có khoảng tin cậy, behavior tree, Motion Command Adapter (chuyển đổi động học, watchdog, máy trạng thái), an toàn (quãng dừng, Collision Monitor, phục hồi, khởi động lại). Lab M03 vẫn là khung.

## 1.1.5 — 2026-12-16
- M02: viết đầy đủ 8 lab (LAB-02-01…08). Thêm `02-lidar-visual-lio/implementations/` (deskew, hiệu chuẩn camera Zhang, ATE/RPE, hiệu chuẩn thời gian và extrinsic LiDAR–IMU, thống kê thời gian chạy, tự lọc và nhiễu loạn nền tảng, phát hiện suy biến từ Hessian) với bộ mô phỏng, test đặc tả và lời giải tham khảo; `env/linux/check-labs.sh` chạy thêm M02. Phần ROS 2/dữ liệu thật (SLAM Toolbox, KISS-ICP, FAST-LIO2, `evo`, driver) chưa được chạy thử.

## 1.1.4 — 2026-12-16
- M02: viết đầy đủ 7 bài học (2.1–2.7): mô hình LiDAR và deskew, ảnh hưởng nền tảng lên cảm biến (vùng mù, pitch/roll, rung, tự lọc), visual SLAM (pinhole/fisheye, hiệu chuẩn, RANSAC, BA, VIO), LiDAR SLAM (LOAM, KISS-ICP, Scan Context), LIO (FAST-LIO2 IEKF, LIO-SAM, hiệu chuẩn extrinsic/thời gian, đồng bộ, suy biến), phương pháp đánh giá (ATE/RPE, căn chỉnh, chất lượng bản đồ, thời gian chạy, `evo`), khung phân tích hệ thống tham chiếu. 

## 1.1.3 — 2026-12-15
- M01: viết đầy đủ 7 lab (LAB-01-01…07) kèm hạ tầng (bộ mô phỏng, test đặc tả) và lời giải tham khảo bằng thư viện chuẩn ở `01-estimation-slam-math/implementations/`; `env/linux/check-labs.sh` chạy thêm các kiểm tra M01.
- Bài 1.7: xác nhận bằng số công thức Kabsch 2D.

## 1.1.2 — 2026-12-15
- M01: viết đầy đủ 9 bài học (1.1–1.9): bài toán SLAM, lọc Bayes (KF/EKF/ESKF/IEKF/UKF/particle), manifold, factor graph và NLS, IMU và preintegration, pose graph, scan matching, biểu diễn bản đồ, NEES/NIS. Lab M01 vẫn là khung.

## 1.1.1 — 2026-12-15
- M00 hoàn chỉnh: 6 bài học (0.1–0.6) và 6 lab (LAB-00-01…06) kèm mã nền/test (`00-foundations/implementations/`).
- Thêm `env/`: script dựng môi trường WSL2/Ubuntu + ROS 2 Humble.

## 1.1 — 2026-12-15
- Bản tiếng Việt đầu tiên, đa nền tảng (xem CURRICULUM.md, mục 0.1).
- Dựng cấu trúc repo, khung bài học và lab sinh tự động từ CURRICULUM.md.

## 1.0
- Bản đầu tiên, tập trung capstone robot bốn chân.

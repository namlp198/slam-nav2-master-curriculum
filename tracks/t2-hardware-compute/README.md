<!-- Tách từ CURRICULUM.md -->

## T2 — Khởi Tạo Phần Cứng và Ngân Sách Tính Toán

**Lịch hoạt động**

| Học phần | Hoạt động Bắt buộc của Mạch T2 |
|---|---|
| **M02** | Chạy driver LiDAR 3D & IMU + đồng bộ PTP/chrony trên máy tính mục tiêu (hoặc Docker khóa tài nguyên ở `Mode S`); đo CPU/RAM cơ sở |
| **M03** | Đo tải CPU & độ rung chu kỳ lặp của Nav2 + bộ điều khiển MPPI; thông mạch Giao diện Chuyển động |
| **M04** | Khởi tạo bộ thu GNSS/RTK + luồng NTRIP (hoặc Gazebo NavSat + rosbag RTK thực địa ở `Mode S`) |
| **M05** | Đo chi phí CPU/GPU của bản đồ địa hình 2.5D; chốt phân bổ chạy trên CPU hay GPU |
| **M06** | Đo tổng ngân sách toàn hệ thống ở tải nặng nhất & kiểm thử ngâm nhiệt; đảm bảo **dự phòng ≥ 20–30% CPU & RAM** |

**Biểu mẫu Ngân sách Tính toán (`tracks/t2-hardware-compute/compute-budget.md`)**

| Phân hệ | CPU (% tổng số nhân) | GPU (%) | RAM (MB) | Tần số lặp (Hz) | Độ trễ P95 (ms) | Phần cứng đo / Giới hạn Container |
|---|---:|---:|---:|---:|---:|---|
| Driver LiDAR + lọc tự thân + khử méo | | | | | | |
| 3D LIO / SLAM / Định vị Bản đồ | | | | | | |
| EKF `robot_localization` + chính sách GNSS | | | | | | |
| Địa hình 2.5D + Phát hiện Chướng ngại âm | | | | | | |
| Nav2 (Planner + MPPI/RPP + Costmaps + CM) | | | | | | |
| Motion Command Adapter + Mission Engine | | | | | | |
| Ghi Hộp đen MCAP + Chẩn đoán + Cổng API | | | | | | |
| **Tổng Đỉnh tải / Dự phòng Còn lại (≥ 25%)** | | | | — | — | |

# Ngân sách tính toán và nhiệt (T2)

> Điền dần từ M02 đến M06. Mode S: đo trong container khóa tài nguyên (`--cpus`, `--memory`), ghi hệ số quy đổi; bài nhiệt ghi *Chờ phần cứng thực*.

- Platform Profile / Mode: …
- Phần cứng đo hoặc giới hạn container: …
- Commit / phiên bản: …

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

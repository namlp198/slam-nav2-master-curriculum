<!-- Tách từ CURRICULUM.md -->

## T4 — Các Cột Mốc Đồ Án Tích Hợp Cuốn Chiếu (Capstone Milestones)

| Cột mốc | Hoàn thành cuối | Trạng thái Hệ thống Đồ án Kiểm chứng được |
|---|---|---|
| **CM0** | M00 (Tuần 4) | Hồ sơ Nền tảng v1 (`profile.yaml`), chốt Chế độ `Mode H/S`, cây URDF/TF2 chuẩn, kiểm tra xong bag MCAP đầu tiên |
| **CM1** | M01 (Tuần 8) | Bộ lọc ESKF trên đa tạp (đạt chuẩn NEES/NIS), công cụ ICP & đồ thị tư thế bền vững vượt qua toàn bộ unit test |
| **CM2** | M02 (Tuần 13) | Dây chuyền LiDAR+IMU đã hiệu chuẩn tạo được bản đồ 3D/2D khu vực thử nghiệm kèm báo cáo `evo` ATE/RPE |
| **CM3** | M03 (Tuần 18) | Nav2 (`TwistStamped`) chạy khép kín trên Hồ sơ Nền tảng + watchdog của Motion Command Adapter + `CollisionMonitor` đúng cỡ |
| **CM4** | M04 (Tuần 23) | Định vị đa cảm biến hai khung (`map`/`odom`) + Chính sách GNSS `G0–G3` + Ngân sách Trôi + Bàn giao Trong nhà/Ngoài trời |
| **CM5** | M05 (Tuần 28) | Plugin `TraversabilityLayer` 2.5D & phát hiện chướng ngại âm chạy trong Nav2 + Mission Execution Engine lưu bền trạng thái |
| **CM6** | M06 (Tuần 33) | Ngăn xếp tối ưu Composable chạy qua `systemd`/Docker, `/diagnostics`, hộp đen MCAP, vượt 6 bài tiêm lỗi, có cổng CI hồi quy bag |
| **CM7** | M07 (Tuần 35) | Mission & Telemetry API có phiên bản + Giao diện UI điều hành chạy thông suốt trên **hai Hồ sơ Nền tảng** |
| **CM8** | M07 (Tuần 36) | Thực thi xong toàn bộ bài nghiệm thu `CAP-xxx`, ký duyệt Hồ sơ An toàn, phát hành `v1.0.0` & Sổ tay Triển khai Hiện trường |

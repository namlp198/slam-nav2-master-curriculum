# Danh mục dataset

Chỉ lưu danh mục và script tải ở đây; tệp lớn lưu ở nơi khác (NAS, bucket) và ghi đường dẫn.

| Tên | Loại cảm biến | Ground truth | Giấy phép | Nguồn | Dùng ở lab |
|---|---|---|---|---|---|
| Newer College | LiDAR + IMU (cầm tay, robot chân) | Quét laser Leica TLS | _kiểm tra trước khi dùng_ | trang dự án | LAB-02-04 |
| Hilti SLAM Challenge | LiDAR + IMU + camera | Máy toàn đạc | _kiểm tra_ | trang dự án | LAB-02-04, 02-06 |
| M2DGR | LiDAR 3D, IMU, encoder, camera, GNSS/RTK | RTK/INS, MoCap (tùy chuỗi) | _kiểm tra_ | repo tác giả | Mode S: LAB-02-06, M04 |
| UrbanNav | LiDAR, IMU, GNSS đô thị | RTK/INS | _kiểm tra_ | repo tác giả | Mode S: LAB-04-07, 05-06 |
| BotanicGarden / Rellis-3D | Địa hình tự nhiên, camera, LiDAR | tùy bộ | _kiểm tra_ | trang dự án | M05 (địa hình, ngữ nghĩa ☆) |

Tính sẵn có và giấy phép của các bộ trên chưa được tác giả xác minh: kiểm tra tại nguồn và ghi SHA256 vào `catalogue.yaml`.

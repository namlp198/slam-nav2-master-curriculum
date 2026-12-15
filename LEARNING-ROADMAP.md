# Lộ trình học 32 tuần

| Module | Chủ đề | Thời lượng | Tuần |
|---|---|---:|---|
| M00 | Toán, Robotics và ROS 2 nền tảng | 3 tuần | 1–3 |
| M01 | Toán SLAM và ước lượng trạng thái | 4 tuần | 4–7 |
| M02 | LiDAR, Visual và LiDAR-Inertial SLAM | 5 tuần | 8–12 |
| M03 | Kiến trúc ROS 2 Nav2 và thích ứng nền tảng | 5 tuần | 13–17 |
| M04 | Định vị, Sensor Fusion và GNSS/RTK | 4 tuần | 18–21 |
| M05 | Điều hướng nâng cao: địa hình, ngoài trời và nhiệm vụ | 4 tuần | 22–25 |
| M06 | Tích hợp hệ thống, hiệu năng và độ tin cậy | 4 tuần | 26–29 |
| M07 | Phát triển sản phẩm robot tự hành | 3 tuần | 30–32 |
| **Tổng** | | **32 tuần** | |

## Nhịp học mỗi tuần (15–20 giờ)

| Hoạt động | Tỉ lệ |
|---|---:|
| Lý thuyết và toán học | 20% |
| Đọc tài liệu và mã nguồn | 20% |
| Thực hành cài đặt | 35% |
| Kiểm thử và đo lường | 20% |
| Ghi chú và ôn tập | 5% |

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

| Tuần | Module | Việc chính | Xong |
|---|---|---|---|
| 1–3 | M00 | Platform Profile v1, URDF, cây TF, bag đầu tiên (CM0) | ☐ |
| 4–7 | M01 | Bộ lọc, ICP, pose graph, NEES/NIS (CM1) | ☐ |
| 8–12 | M02 | Driver cảm biến, LIO, ATE/RPE trên dữ liệu thật (CM2) | ☐ |
| 13–17 | M03 | Nav2 trên nền tảng, adapter, quãng đường dừng (CM3) | ☐ |
| 18–21 | M04 | Fusion, GNSS policy, drift budget (CM4) | ☐ |
| 22–25 | M05 | Lớp địa hình, mission FSM, tuyến ngoài trời (CM5) | ☐ |
| 26–29 | M06 | Triển khai, chẩn đoán, fault injection, CI (CM6) | ☐ |
| 30–32 | M07 | API, UI, nghiệm thu (CM7, CM8) | ☐ |

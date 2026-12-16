# SLAM & Nav2 Master Curriculum (tiếng Việt)

Giáo trình 36 tuần (lộ trình tăng tốc 32 tuần) về SLAM, định vị, sensor fusion và điều hướng tự hành với ROS 2 Nav2, áp dụng cho **mọi lớp robot di động** (bánh vi sai, skid-steer/xích, Ackermann, omni/mecanum, robot chân).

- Phiên bản: **1.2** · Stack lõi: Ubuntu 24.04, ROS 2 Jazzy (Humble chỉ khi phần cứng bắt buộc), C++17/20, Python 3
- Hai chế độ thực thi: **Mode H** (phần cứng đầy đủ) và **Mode S** (mô phỏng + dữ liệu thực địa), xem `CURRICULUM.md` mục 2.4
- Tài liệu gốc đầy đủ: [CURRICULUM.md](CURRICULUM.md)
- Lộ trình theo tuần: [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)

## Bắt đầu

1. Đọc `CURRICULUM.md` mục 1–3 (tổng quan, Platform Profile, cấu trúc).
2. Điền [`platform/profile-sheet.md`](platform/profile-sheet.md) và [`platform/profile.yaml`](platform/profile.yaml).
3. Vào [`00-foundations/`](00-foundations/README.md) và làm theo thứ tự bài học và lab.
3b. Dựng môi trường thực hành: chạy `env/windows/setup-wsl2.ps1` (Windows/WSL2) hoặc `bash env/linux/bootstrap.sh` (Ubuntu), xem [env/README.md](env/README.md).
4. Sau mỗi module: nộp bằng chứng (ghi chú, phân tích mã nguồn, thí nghiệm, số đo, bài học lỗi) vào `reports/`, cập nhật sổ mối nguy ở `tracks/t1-safety/`.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `00-…07-…` | Một thư mục mỗi module: `README.md` (đề cương), `lessons/` (bài học), `labs/` (lab) và thư mục làm việc |
| `tracks/` | T1 An toàn, T2 Phần cứng và ngân sách tính toán, T3 Đánh giá, T4 Milestone capstone |
| `capstone/` | Yêu cầu, kiến trúc, kế hoạch và kết quả kiểm thử nghiệm thu, ma trận truy vết |
| `platform/` | Platform Profile của robot bạn |
| `templates/` | Mẫu bài học, lab, phân tích mã nguồn, dự án |
| `datasets/`, `references/`, `reports/` | Danh mục dữ liệu, tài liệu tham khảo, báo cáo |
| `tools/` | Script dựng repo từ `CURRICULUM.md` |
| `env/` | Script dựng môi trường thực hành (WSL2/Ubuntu + ROS 2), xem [env/README.md](env/README.md) |

## Trạng thái nội dung

Repo gồm **8 module**, **55 bài học** và **60 lab**. Hầu hết là khung sinh tự động từ `CURRICULUM.md` (phạm vi chủ đề đã điền sẵn); các tệp còn dòng `Trạng thái: khung` cần được viết chi tiết. Đã viết đầy đủ làm mẫu:

- `00-foundations/lessons/` — toàn bộ 6 bài M00 (0.1–0.6)
- `00-foundations/labs/` — toàn bộ 6 lab M00 (LAB-00-01…06), mã nền và test ở `00-foundations/implementations/`
- `01-estimation-slam-math/lessons/` — toàn bộ 9 bài M01 (1.1–1.9)
- `01-estimation-slam-math/labs/` — toàn bộ 7 lab M01 (LAB-01-01…07), mã nền, test và lời giải tham khảo ở `01-estimation-slam-math/implementations/`
- `02-lidar-visual-lio/lessons/` — toàn bộ 7 bài M02 (2.1–2.7): LiDAR, ảnh hưởng nền tảng, visual SLAM, LiDAR SLAM, LIO, đánh giá, hệ thống tham chiếu
- `02-lidar-visual-lio/labs/` — toàn bộ 8 lab M02 (LAB-02-01…08); LAB-02-01/02/04…08 có mã nền, test và lời giải tham khảo ở `02-lidar-visual-lio/implementations/` (LAB-02-03 là lab ROS 2)
- `03-nav2/lessons/` — toàn bộ 8 bài M03 (3.1–3.8): kiến trúc Nav2, costmap, planner toàn cục, controller cục bộ, ghép với nền tảng, behavior tree, Motion Command Adapter, an toàn và phục hồi. 
- `03-nav2/labs/` + `03-nav2/implementations/` — 9 lab M03 (LAB-03-01..09): lab Nav2/ROS 2 (khởi chạy, mô phỏng profile, AMCL, node BT tùy chỉnh) và lab có mã nền Python (costmap, so sánh planner/controller, behavior tree, Collision Monitor, Motion Command Adapter) kèm test và lời giải tham khảo
- `04-localization-fusion/lessons/` + `labs/` + `implementations/` — toàn bộ 8 bài M04 (4.1–4.8: định vị, odometry, fusion IMU, GNSS/RTK, chính sách chất lượng GNSS, kiến trúc đa cảm biến, chuyển giao trong/ngoài nhà, quản lý bản đồ) và 9 lab (LAB-04-01..09) có mã nền Python, test và lời giải tham khảo; phần ROS 2/GNSS/robot thật chưa được tác giả chạy thử
- `05-advanced-navigation/lessons/` + `labs/` + `implementations/` — toàn bộ 7 bài M05 (5.1–5.7: chướng ngại động, địa hình, chướng ngại âm, nối Nav2, khả năng vượt địa hình, ngoài trời, nhiệm vụ) và 8 lab (LAB-05-01..08); 7 lab có mã nền Python, test và lời giải tham khảo, LAB-05-04 là lab C++/Nav2; phần ROS 2/Nav2/robot thật chưa được tác giả chạy thử

## Quy ước

- `CURRICULUM.md` là nguồn chuẩn. README của từng module được tách từ đó: chỉnh ở `CURRICULUM.md` rồi chạy `python3 tools/build_repo.py .` từ thư mục gốc để tái tạo README module, track và khung bài học/lab. Script không ghi đè bài học và lab đã viết tay (tệp không còn dòng "khung (cần viết").
- Mọi báo cáo ghi rõ: chỉ số, phương pháp, dataset, số lần chạy, Platform Profile và phiên bản phần mềm.
- Đặt tên tệp bằng chữ không dấu, dấu gạch ngang, chữ thường.

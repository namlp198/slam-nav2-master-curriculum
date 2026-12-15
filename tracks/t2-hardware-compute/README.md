<!-- Tách từ CURRICULUM.md -->

## T2 — Bring-up phần cứng và ngân sách tính toán

**Chủ đề**

- Đánh đổi khi chọn cảm biến (tầm, FOV, tần số, giao diện, độ bền thời tiết, chi phí).
- Thiết kế giá lắp và cách ly rung.
- Phân phối nguồn và đầu nối.
- Chọn máy tính và lập ngân sách tài nguyên.

**Hoạt động**

| Khi nào | Hoạt động |
|---|---|
| M02 | Driver LiDAR và IMU trên máy tính đích; đồng bộ thời gian; đo tài nguyên lần đầu |
| M03 | Đo tài nguyên Nav2; bring-up giao diện chuyển động |
| M04 | Bring-up bộ thu GNSS/RTK và đường truyền hiệu chỉnh |
| M05 | Đo tài nguyên lập bản đồ địa hình |
| M06 | Ngân sách toàn stack, thử nhiệt, phương án dự phòng nếu vượt ngân sách |

**Mẫu ngân sách tính toán**

| Thành phần | CPU (% lõi) | GPU (%) | RAM (MB) | Tần số (Hz) | Độ trễ (ms) | Đo trên |
|---|---:|---:|---:|---:|---:|---|
| Driver LiDAR + tiền xử lý | | | | | | |
| LIO / SLAM | | | | | | |
| Fusion định vị | | | | | | |
| Nav2 (planner + controller + costmap) | | | | | | |
| Lập bản đồ địa hình / độ cao | | | | | | |
| Cảm nhận (camera) | | | | | | |
| Ghi dữ liệu + chẩn đoán | | | | | | |
| **Tổng / dư địa** | | | | | | |

Giữ dư địa ít nhất 20–30% cho CPU và bộ nhớ ở tải xấu nhất.

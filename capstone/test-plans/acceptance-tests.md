# Kế hoạch kiểm thử nghiệm thu capstone

## 7.5 Kiểm thử nghiệm thu capstone

### Kiểm thử chung (mọi nền tảng)

| Mã kiểm thử | Kịch bản | Hành vi kỳ vọng |
|---|---|---|
| CAP-001 | Tạo bản đồ trong nhà | Tạo bản đồ lặp lại được, đạt ngưỡng chất lượng bản đồ |
| CAP-002 | Định vị trong nhà | Giữ sai số định vị trong ngưỡng khi đi hết khu vực thử |
| CAP-003 | Nhiệm vụ waypoint trong nhà | Tới goal hợp lệ không va chạm; tỉ lệ thành công ≥ ngưỡng |
| CAP-004 | Nhiệm vụ GNSS/RTK ngoài trời | Bám tuyến trong dung sai ngang |
| CAP-005 | RTK Fixed → Float → standalone | Phát hiện từng lần chuyển và áp dụng chính sách đã định |
| CAP-006 | Mất GNSS tạm thời | Ở trong ngân sách trôi hoặc dừng an toàn |
| CAP-007 | Chuyển tiếp trong/ngoài nhà | Chuyển giao định vị không có cú nhảy nguy hiểm |
| CAP-008 | Chướng ngại động | Tránh, chờ hoặc dừng theo chính sách an toàn |
| CAP-009 | Chướng ngại âm | Phát hiện mép rơi ở tốc độ thử và dừng hoặc đi vòng |
| CAP-010 | Địa hình khó | Từ chối địa hình không an toàn hoặc vượt theo chính sách đã kiểm chứng |
| CAP-011 | Gián đoạn mạng | Giữ hành vi an toàn; khôi phục liên lạc; nhiệm vụ tiếp tục hoặc giữ theo chính sách |
| CAP-012 | Tạm dừng/tiếp tục/hủy/về nhiệm vụ | Chuyển trạng thái xác định |
| CAP-013 | Robot bị bắt cóc / relocalization | Phát hiện mất định vị, dừng và định vị lại |
| CAP-014 | Hỏng cảm biến (LiDAR bị che, mất IMU) | Phát hiện trong thời gian cho phép và vào trạng thái an toàn |
| CAP-015 | E-stop phần cứng | Robot dừng trong quãng đường đã đo, độc lập với phần mềm |
| CAP-016 | Pin yếu | Về home hoặc dừng an toàn với năng lượng dự trữ |
| CAP-017 | Chạy dài | Chạy `<TBD>` giờ không tăng bộ nhớ, không sập, trôi không vượt ngưỡng |

### Kiểm thử đặc thù nền tảng (chọn các mục áp dụng)

| Mã kiểm thử | Profile | Kịch bản |
|---|---|---|
| CAP-P-DD-01 | P-DD | Sàn trơn: phát hiện odometry suy giảm; điều hướng vẫn an toàn |
| CAP-P-SS-01 | P-SS | Quay liên tục trên nền ma sát cao: heading nằm trong ngưỡng |
| CAP-P-AK-01 | P-AK | Lối hẹp cần thao tác nhiều bước, hoặc từ chối đúng nếu không khả thi |
| CAP-P-OM-01 | P-OM | Thao tác ngang kiểu docking trong dung sai vị trí |
| CAP-P-LG-01 | P-LG | Đổi dáng đi và giới hạn tốc độ theo địa hình; dốc và bậc trong giới hạn |

### Mẫu chỉ số nghiệm thu

Điền bảng này trước mọi kiểm thử nghiệm thu. Không tuyên bố nghiệm thu chỉ dựa trên quan sát bằng mắt.

| Chỉ số | Định nghĩa | Phương pháp đo | Ngưỡng | Điều kiện | Số lần chạy |
|---|---|---|---|---|---|
| Sai số định vị trong nhà (phân vị 95) | Sai số vị trí so với ground truth | Điểm mốc khảo sát / máy toàn đạc | `<TBD>` m | Khu vực thử, tốc độ danh định | ≥ `<TBD>` |
| Sai số tuyến ngang ngoài trời | Sai số cross-track | RTK độc lập | `<TBD>` m | RTK Fixed | |
| Trôi cục bộ khi mất GNSS | Sai số vị trí trên 100 m | RTK độc lập | `<TBD>` % | Mất `<TBD>` s | |
| Tỉ lệ điều hướng thành công | Goal tới được / goal gửi đi | Bộ chạy kịch bản | ≥ `<TBD>` % | Bộ kịch bản đã định nghĩa | |
| Quãng đường dừng ở tốc độ tối đa | Khoảng từ lúc kích hoạt đến đứng yên | Đo trên sàn | ≤ `<TBD>` m | Mỗi loại bề mặt | |
| Thời gian phản ứng E-stop | Từ kích hoạt đến động cơ dừng | Tín hiệu đã ghi | ≤ `<TBD>` ms | | |
| Tầm phát hiện chướng ngại âm | Khoảng cách tại lần phát hiện đầu | Ghi log + đo | ≥ `<TBD>` m | Tốc độ tối đa | |
| Thời gian phục hồi sau mất mạng | Thời gian tới trạng thái an toàn / tiếp tục | Log | ≤ `<TBD>` s | | |
| Tỉ lệ hoàn thành nhiệm vụ | Hoàn thành / bắt đầu | Log nhiệm vụ | ≥ `<TBD>` % | | |
| Số lần can thiệp | Can thiệp của người vận hành trên km hoặc giờ | Log | ≤ `<TBD>` | | |

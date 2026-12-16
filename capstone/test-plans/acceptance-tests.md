# Kế hoạch kiểm thử nghiệm thu capstone

## 7.5 Danh mục Bài kiểm thử Nghiệm thu Đồ án (Capstone Acceptance Tests)

#### Các bài kiểm thử chung (Bắt buộc cho Mọi Hồ sơ Nền tảng)

| Mã Test | Kịch bản Kiểm thử | Hành vi Kỹ thuật Kỳ vọng (Tiêu chí Đạt) | Quy tắc Thực thi cho `Mode S` |
|---|---|---|---|
| **CAP-001** | Lập bản đồ 3D/2D trong nhà | Tạo bản đồ khép vòng đạt ngưỡng độ dày tường & sai số khép vòng lặp lại qua ≥ 3 lần dựng | Tập dữ liệu phần cứng thô trong nhà + bản sao Gazebo |
| **CAP-002** | Định vị trên bản đồ trong nhà | Sai số tư thế P95 nằm trong ngưỡng trên toàn khu vực thử nghiệm kể cả khi có vật cản động | Đối chiếu Ground Truth Gazebo + tập dữ liệu |
| **CAP-003** | Nhiệm vụ đa điểm trong nhà | Đến đích hợp lệ không va chạm; tỷ lệ thành công ≥ ngưỡng cam kết qua ≥ 15 lượt chạy | Trình chạy đa kịch bản tự động trên Gazebo |
| **CAP-004** | Lộ trình GNSS/RTK ngoài trời | Bám hành lang lộ trình có hàng rào địa lý với sai số lệch ngang trong ngưỡng ở trạng thái `G0` | Thế giới ngoài trời Gazebo + phát lại rosbag RTK thực |
| **CAP-005** | Suy giảm `G0 Fixed → G1 Float → G2` | Phát hiện chính xác từng bước chuyển; tự động nới phương sai & hạ trần tốc độ đúng chính sách M04 | Tiêm biên dạng suy giảm phương sai / tuổi dữ liệu NavSat |
| **CAP-006** | Mất hoàn toàn sóng GNSS (`G3`) | Tiếp tục đi an toàn trong phạm vi Ngân sách Trôi; chủ động phanh dừng an toàn ngay khi chạm trần ngân sách | Cắt hoàn toàn topic NavSat giữa hành trình |
| **CAP-007** | Chuyển tiếp Trong nhà ↔ Ngoài trời | Đi xuyên qua cửa tòa nhà khứ hồi mượt mà, không nhảy bậc `map → odom` gây giật bánh lái/chân | Thế giới Gazebo ghép liền trong nhà - sân ngoài trời có mái che mất sóng GNSS |
| **CAP-008** | Vật cản động cắt ngang đột ngột | `CollisionMonitor` / bộ điều khiển cục bộ giảm tốc hoặc dừng hẳn không chạm vật cản, tự đi tiếp khi thoáng | Kịch bản nhân vật/xe cắt ngang tại góc khuất |
| **CAP-009** | Chướng ngại âm (hố sụt / mép bậc) | Phát hiện hố / mép sàn kho ở vận tốc tiếp cận tối đa cho phép và dừng trước mép hoặc vòng tránh an toàn | Thế giới Gazebo có hố sâu/bậc sụt + bag thực tế quay mép vỉa hè/hố |
| **CAP-010** | Phân biệt dốc hợp lệ & địa hình cấm | Leo qua dốc hợp lệ (`≤ giới hạn hồ sơ`), từ chối không lao vào dốc đứng quá ngưỡng hoặc bậc quá cao | Sa hình thử nghiệm đa độ dốc & nền gồ ghề |
| **CAP-011** | Đứt kết nối mạng trạm điều hành | Giữ hành vi an toàn (đi tiếp chặng hoặc dừng giữ theo chính sách); tự đồng bộ lại giao diện UI khi có mạng mà không cần khởi động lại | Ngắt kết nối API/WebSocket trong 60 giây giữa nhiệm vụ |
| **CAP-012** | Vòng đời nhiệm vụ & khôi phục sập nguồn | Chuyển trạng thái tất định cho `Pause`, `Resume`, `Cancel`, `RTH`, và khôi phục đúng chặng khi khởi động lại node Nhiệm vụ | Bộ kiểm thử tích hợp máy trạng thái tự động |
| **CAP-013** | Robot bị bắt cóc / mất dấu định vị | Phát hiện sự phân kỳ hiệp phương sai/lệch khớp bản đồ trong thời gian quy định, dừng xe và tái định vị hoặc báo người vận hành | Dịch chuyển tức thời vị trí robot / nạp sai tư thế đầu |
| **CAP-014** | Hỏng cảm biến sống còn | Rút/hạ gục LiDAR hoặc IMU → về trạng thái an toàn trong ngưỡng thời gian phản ứng + tự trích xuất file hộp đen MCAP | Bắn `SIGKILL` tiến trình driver & cắt luồng topic |
| **CAP-015** | Nút dừng khẩn cấp E-stop Phần cứng | Nút E-stop vật lý ngắt chuyển động trong phạm vi $d_{\text{stop}}$ hoàn toàn độc lập với phần mềm ROS | *Mode S:* Kiểm chứng watchdog Adapter; ghi rõ nhãn `HW-UNVERIFIED` |
| **CAP-016** | Dự trữ pin yếu | Tự động kích hoạt `Return-to-Home` hoặc đỗ an toàn trước khi chạm sàn điện áp/SOC nguy hiểm | Mô phỏng đường cong xả pin BMS |
| **CAP-017** | Chạy bền ngâm tải dài hạn | Chạy tuần tra liên tục trong `<TBD>` giờ không sập node, độ trôi tăng RAM RSS `< 5%`, không bị bóp xung nhiệt | Container khóa cứng tài nguyên + chạy lặp Gazebo headless |

#### Các bài kiểm thử Đặc thù theo Hồ sơ Nền tảng

| Mã Test | Hồ sơ | Kịch bản Kiểm chứng Đặc thù Bắt buộc |
|---|---|---|
| **CAP-P-DD-01** | **P-DD** | Đi qua vệt sàn trơn gây trượt quay bánh: hợp nhất IMU/LIO kìm giữ không cho góc yaw văng lệch; xe vẫn giữ trong hành lang |
| **CAP-P-SS-01** | **P-SS** | Thực hiện liên tiếp 10 cú ngoặt $90^\circ$/$180^\circ$ trên nền ma sát cao: sai số góc hướng vẫn bị chặn trong ngưỡng bất chấp trượt xích nặng |
| **CAP-P-AK-01** | **P-AK** | Ngõ hẹp / đường cụt bắt buộc thực hiện quay đầu nhiều đỏ Reeds-Shepp (K-turn) đúng bán kính tối thiểu (và từ chối sạch mục tiêu đòi xoay tại chỗ) |
| **CAP-P-OM-01** | **P-OM** | Di chuyển trượt ngang (strafing) cập bến đỗ chính xác vào vị trí trong dung sai XY + góc yaw hẹp |
| **CAP-P-LG-01** | **P-LG** | Tự động chuyển dáng đi / trần tốc độ khi chuyển từ sàn phẳng → leo dốc → bước qua bậc gờ trong biên ổn định của hãng + dừng đứng/ngồi giảm chấn an toàn |

#### Biểu mẫu Chỉ tiêu Nghiệm thu (kèm Dải Giá trị Tham chiếu Mẫu v1.2)

Điền con số đã tính toán của nền tảng vào mọi ô `<TBD>` **trước khi** chạy nghiệm thu. Cột Tham chiếu mẫu v1.2 minh họa chỉ tiêu thực tế điển hình của một robot tự hành chạy vận tốc `1.0–1.5 m/s`:

| Chỉ tiêu Đo lường | Định nghĩa | Phương pháp Đo | Ngưỡng Cam kết của Học viên | Dải Tham chiếu Mẫu v1.2 (Robot `1.0–1.5 m/s`) | Điều kiện Đo | Số lượt tối thiểu |
|---|---|---|---|---|---|---:|
| **Sai số định vị trong nhà (P95)** | Phân vị thứ 95 sai số vị trí/góc so với GT | MoCap / Toàn đạc / TLS / GT mô phỏng | `≤ <TBD> m` | `≤ 0.05 – 0.10 m` (XY), `≤ 2.0°` (Yaw) | Vận tốc hành trình định mức | `≥ 10` |
| **Sai số bám ngang ngoài trời (P95)** | Độ lệch ngang so với tim lộ trình | RTK độc lập thứ 2 / GT mô phỏng | `≤ <TBD> m` | `≤ 0.10 – 0.20 m` | Trạng thái `G0` RTK Fixed | `≥ 10` |
| **Tốc độ trôi khi mất hẳn GNSS** | Sai số vị trí ngang trên mỗi 100 m đi được | RTK độc lập / GT tập dữ liệu | `≤ <TBD> %` | `≤ 0.8 – 2.0 %` quãng đường | Mất sóng GNSS hoàn toàn 60–120 s | `≥ 5` |
| **Tỷ lệ điều hướng tới đích thành công** | Số đích hợp lệ tới nơi an toàn / tổng số gửi | Trình chạy kịch bản tự động | `≥ <TBD> %` | `≥ 95 %` (bắt buộc `0` va chạm) | Tập kịch bản đông vật cản + cửa hẹp + động | `≥ 20` |
| **Quãng đường phanh dừng ở tốc độ tối đa** | Từ thời điểm kích hoạt tới khi bánh/chân dừng hẳn | Đo vạch sàn + log đồng bộ | `≤ <TBD> m` | `≤ 0.45 – 0.75 m` (tại `1.2 m/s`) | Đo riêng trên từng loại mặt sàn | `≥ 10` |
| **Độ trễ ngắt lệnh E-stop / Watchdog** | Từ lúc xảy ra lỗi/nhấn nút tới khi lệnh cơ cấu về 0 | Tín hiệu phần cứng / vết trace ROS | `≤ <TBD> ms` | `≤ 50 ms` (E-stop cứng), `≤ 150 ms` (Watchdog mềm) | Khi tải CPU đang ≥ 80% | `≥ 10` |
| **Tầm phát hiện sớm chướng ngại âm** | Khoảng cách ngang lúc đánh dấu `LETHAL` tin cậy đầu tiên | Log costmap + vị trí mép hố thực | `≥ <TBD> m` | `≥ d_stop(v_max,neg) + 0.8 m` (với quãng phanh mẫu `0.45 – 0.75 m` là `≥ 1.25 – 1.55 m`) | Tiến về phía miệng hố ở tốc độ $v_{\max,\text{neg}}$ | `≥ 10` |
| **Thời gian về trạng thái an toàn khi mất cảm biến/mạng** | Từ lúc mất LiDAR/Wi-Fi tới lúc vào trạng thái an toàn | Log gắn nhãn thời gian khi tiêm lỗi | `≤ <TBD> s` | `≤ 0.3 – 0.5 s` (Cảm biến), `≤ 1.0 s` (Mạng) | Đang chạy tốc độ hành trình | `≥ 5` |
| **Thời gian chạy ngâm tải & độ trôi RAM** | Thời lượng chạy liên tục & độ dốc tăng bộ nhớ RSS | Log `psutil` / `tegrastats` | `≥ <TBD> giờ` | `≥ 4 giờ` (`Mode H`) / `≥ 8 giờ` (`Mode S`), tăng RAM `< 5%` | Chạy tuần tra lặp vòng liên tục | `1–2` |
| **Quãng đường trung bình giữa hai lần can thiệp (MDBI)** | Tổng số km tự hành / số lần con người phải cứu | Log nhiệm vụ & phân xử tay cầm | `≥ <TBD> km` | `≥ 2.0 – 5.0 km` giữa hai lần can thiệp | Vòng tuần tra hỗn hợp trong/ngoài trời | Tích lũy |
| **Tỷ lệ hoàn thành nhiệm vụ** | Nhiệm vụ hoàn thành / đã bắt đầu | Log nhiệm vụ | `≥ <TBD> %` | `≥ 90 %` | Vòng tuần tra hỗn hợp trong/ngoài trời | `≥ 20` |

<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

## M06 — Tích Hợp Hệ Thống, Hiệu Năng Thời Gian Thực và Độ Tin Cậy

**Thời lượng:** 5 tuần (4 tuần đối với lộ trình tăng tốc 32 tuần)

### Mục tiêu học tập

- Triển khai trọn bộ ngăn xếp phần mềm robot một cách tất định, tái lập được lên máy tính nhúng mục tiêu (hoặc container khóa cứng tài nguyên tương đương ở `Mode S`).
- Triệt tiêu các nút thắt cổ chai của tầng trung gian ROS 2, tuần tự hóa dữ liệu (serialization) và bộ lập lịch callback (executors) bằng kỹ thuật gom node nội tiến trình, tinh chỉnh RMW/DDS và đo vết bằng `ros2_tracing`.
- Thiết kế độ tin cậy chuẩn công nghiệp: trình tự khởi động / tắt máy có thứ tự, watchdog phần cứng & phần mềm, gom hợp chẩn đoán `/diagnostics` và hộp đen ghi dữ liệu sự cố (flight recorder).
- Xây dựng dây chuyền CI tự động chạy unit test, kiểm thử kịch bản Gazebo không giao diện (headless) và **cổng kiểm thử hồi quy định lượng bằng rosbag**.

### Chủ đề chi tiết

#### 6.1 Máy tính nhúng và triển khai

- Kiến trúc ARM64 nhúng (NVIDIA Jetson Orin Nano Super / Orin NX / AGX Orin) so với máy tính công nghiệp x86 NUC: ghim nhân CPU (core pinning), giới hạn bộ nhớ hợp nhất CPU-GPU, băng thông ghi đĩa NVMe khi thu bag, chế độ công suất (`nvpmodel`, `jetson_clocks`) và ngưỡng bóp xung do quá nhiệt (thermal throttling).
- Thực tế tương thích BSP: khớp nối NVIDIA JetPack 6.x (nhân Ubuntu 22.04 / môi trường container 24.04) với ROS 2 Jazzy hoặc Humble.
- Chiến lược đóng gói triển khai: container Docker / OCI đa tầng tái lập được (cấu hình `--network=host` hoặc bộ định tuyến Zenoh/DDS, ánh xạ quy tắc `udev` thiết bị, runtime GPU) so với đóng gói `.deb` bản địa (`bloom`).
- Điều phối dịch vụ bằng `systemd`: thứ tự phụ thuộc khởi động (`After=`, `Requires=`), chính sách tự khởi động lại có giãn cách, tắt tiến trình êm ái qua `SIGINT` lifecycle và kết nối watchdog hệ điều hành / phần cứng.

#### 6.2 Hiệu năng ROS 2

- Cơ chế bên trong của Executor: bẫy đói tài nguyên của `SingleThreadedExecutor`, cách dùng `MultiThreadedExecutor` kết hợp nhóm callback loại trừ tương hỗ (`MutuallyExclusive`) so với cho phép vào lại (`Reentrant`), và `EventsExecutor`.
- Truyền thông không sao chép / chi phí thấp: **Composable Nodes (`rclcpp_components`)** bật `use_intra_process_comms: true` cho các luồng dữ liệu nặng như đám mây điểm 3D `PointCloud2` và ảnh `Image`.
- Kỹ nghệ tinh chỉnh tầng RMW / Middleware:
  - Tinh chỉnh **Cyclone DDS** / **Fast DDS** (khóa danh sách card mạng cho phép trên robot có nhiều giao diện mạng như 4G + Wi-Fi + cổng Ethernet riêng của LiDAR; tăng bộ đệm nhận socket hệ điều hành `rmem_max` để chấm dứt lỗi rớt gói đám mây điểm âm thầm; lưu ý bẫy Shared Memory khi chạy xuyên qua Docker).
  - **RMW Zenoh (`rmw_zenoh_cpp`)** (Tier-1 chính thức từ ROS 2 Kilted; trên Jazzy có gói cài nhưng chưa phải Tier-1): giải quyết triệt để bão gói tin khám phá mạng (discovery storms) qua Wi-Fi khi kết nối với trạm điều hành.
- Đo vết hiệu năng tất định: `ros2_tracing` (LTTng), `perf`, `tegrastats` / `jtop`, và lập ngân sách độ trễ toàn trình từ lúc photon chạm cảm biến đến lúc lệnh xuống cơ cấu chấp hành.
- Tăng tốc phần cứng chuyên dụng (`Isaac ROS` NITROS, `nvblox`, TensorRT) ☆.

#### 6.3 Tích hợp cảm biến

- Các chuẩn giao tiếp công nghiệp: SocketCAN (điều khiển động cơ / BMS pin), RS-485/UART, Gigabit Ethernet (LiDAR / camera công nghiệp) và cố định tên cổng `/dev/robot_*` bằng quy tắc `udev`.
- Kiến trúc đồng bộ thời gian toàn hệ thống: `linuxptp` (`ptp4l` + `phc2sys`) đồng bộ đồng hồ phần cứng LiDAR với máy tính chủ, `chrony` giữ chuẩn đồng hồ hệ thống qua NTP/PPS, và quy tắc chống nhảy ngược đồng hồ sau khi khởi động (tuyệt đối không bước nhảy lùi đồng hồ hệ thống khi các bộ định thời ROS 2 và bộ đệm TF2 đang chạy!).
- Kiểm tra tính toàn vẹn dữ liệu hiệu chuẩn lúc khởi động: đối chiếu mã băm/phiên bản file hiệu chuẩn với mã định danh khung robot, từ chối cho phép lăn bánh nếu nạp nhầm file hiệu chuẩn của xe khác.

#### 6.4 Kiến trúc phần mềm

- Ranh giới cô lập tiến trình: bắt buộc tách riêng **Motion Command Adapter** và **Bộ giám sát Sức khỏe/An toàn** sang tiến trình hệ điều hành độc lập có độ ưu tiên cao, tách rời khỏi các tiến trình SLAM / Nhận thức 3D nặng nề — đảm bảo nếu PCL bị lỗi phân đoạn bộ nhớ (`segfault`) hay hệ thống hết RAM (`OOM kill`), watchdog sẽ lập tức phanh xe êm ái thay vì treo cứng luồng điều khiển động cơ.
- Hệ thống chẩn đoán tập trung `/diagnostics` (`diagnostic_updater` + `diagnostic_aggregator`) theo dõi tần số/độ rung chu kỳ topic, độ trễ TF, nhiệt độ CPU/GPU, dung lượng ổ cứng trống, điện áp pin và trạng thái định vị.
- **Chính sách Hộp đen "Flight Recorder":** ghi vòng tròn liên tục (`rosbag2` MCAP) các topic nhẹ thiết yếu (`tf`, `cmd_vel`, `odom`, `diagnostics`, `gnss`) kết hợp **chụp lưu tự động theo sự kiện** (giữ lại ±30 giây dữ liệu LiDAR 3D / camera thô trước và sau khoảnh khắc nhấn E-stop, phát sinh lỗi hệ thống, `CollisionMonitor` phanh gấp hoặc người vận hành bấm đánh dấu) kèm cơ chế tự xóa xoay vòng giữ hạn mức dung lượng đĩa.
- An ninh mạng cơ bản cho robot: tách mạng LAN cảm biến nội bộ khỏi card Wi-Fi ra ngoài, quy tắc tường lửa, SROS2 / xác thực API điều khiển từ xa ☆.

#### 6.5 Kỹ thuật độ tin cậy

- Danh mục 6 kịch bản tiêm lỗi bắt buộc:
  1. Rút cáp Ethernet LiDAR / đóng băng dữ liệu quét rỗng.
  2. Treo dòng dữ liệu IMU hoặc tiêm gai giá trị `NaN`.
  3. Ngắt anten GNSS / giả lập cú nhảy đa đường 50 m.
  4. Bắn tín hiệu `SIGKILL` (`kill -9`) hạ gục đột ngột tiến trình `controller_server` hoặc node LIO khi xe đang chạy.
  5. Bơm tải giả lập chiếm 95% CPU / RAM bằng `stress-ng`.
  6. Ngắt kết nối Wi-Fi tới trạm điều hành ngay giữa lúc xe đang di chuyển tự hành.

#### 6.6 Kiểm thử và CI

- Kiểm thử đơn vị (`gtest`, `pytest`) và kiểm thử tích hợp đa node (`launch_testing`).
- Chạy kiểm thử kịch bản Gazebo Harmonic không màn hình (headless) trong dây chuyền CI.
- **Cổng kiểm thử hồi quy định lượng bằng Rosbag trên CI:** tự động phát lại một tập dữ liệu chuẩn MCAP đã khóa phiên bản qua nhánh SLAM/Định vị ở mỗi Pull Request và tự động đánh trượt bản build nếu sai số ATE RMSE xấu đi quá `5%`, RPE suy giảm hoặc độ trễ xử lý trung bình vượt ngân sách cho phép.

### Bài thực hành Lab

- **LAB-06-01 [P]:** Xây dựng gói khởi tạo tổng thể đa cấu hình (`robot_bringup`) tự động nạp đúng hiệu chuẩn theo mã robot và chạy bước tự kiểm tra an toàn trước khi cho phép di chuyển (pre-flight self-checks) *(tích lũy vào Dự án P12)*.
- **LAB-06-02:** Đóng gói toàn bộ ngăn xếp thành dịch vụ `systemd` (chạy bản địa hoặc qua container Docker) có thứ tự phụ thuộc khởi động, quy tắc `udev` (`Mode H`) và trình tự tắt sạch *(tích lũy vào Dự án P12)*.
- **LAB-06-03:** Chuyển đổi nhánh xử lý băng thông lớn (tiền xử lý LiDAR → địa hình 2.5D / costmap) sang `ComposableNode` giao tiếp nội tiến trình và tinh chỉnh bộ đệm socket DDS; đo đối chứng độ trễ toàn trình, tỷ lệ rớt gói và tải CPU **trước và sau tối ưu** bằng `ros2_tracing` / `perf` *(tích lũy vào Dự án P12)*.
- **LAB-06-04:** Triển khai `diagnostic_aggregator` phủ kín mọi phân hệ trọng yếu cùng bộ ghi hộp đen MCAP xoay vòng tự động có giới hạn dung lượng ổ đĩa *(tích lũy vào Dự án P12)*.
- **LAB-06-05:** Thực hiện bài kiểm thử ngâm tải nhiều giờ liên tục (`Mode H` chạy trên robot/bệ thử; `Mode S` chạy tuần hoàn Gazebo trong container khóa cứng tài nguyên) theo dõi đồ thị bộ nhớ RSS (đảm bảo không rò rỉ bộ nhớ), nhiệt độ CPU/GPU và độ trễ TF *(tích lũy vào Dự án P12)*.
- **LAB-06-06:** Thực thi đủ **6 kịch bản Tiêm lỗi** (Mục 6.5); đo chính xác thời gian phát hiện lỗi và đối chiếu hành vi chuyển về trạng thái an toàn với yêu cầu trong Sổ đăng ký mối nguy *(tích lũy vào Dự án P12)*.
- **LAB-06-07:** Thiết lập pipeline GitHub Actions / GitLab CI tự động chạy unit test, `launch_testing` và **cổng kiểm thử hồi quy chỉ số ATE / độ trễ trên file MCAP mẫu** *(hoàn tất Dự án P12)*.

### Sản phẩm bàn giao

- Dự án **P12** (Ảnh Hệ thống / Quy trình Triển khai Sản phẩm, Báo cáo Đo vết Ngân sách Tính toán & Độ trễ, Phân hệ Chẩn đoán & Hộp đen Sự cố, Biên bản Kiểm chứng Tiêm lỗi, và Pipeline Kiểm thử Hồi quy CI).

### Hoạt động theo Mạch xuyên suốt

- **T1:** Nghiệm thu thời gian phản ứng khi tiêm lỗi và đo thời gian ngắt E-stop phần cứng (`Mode H`) khớp với các biện pháp giảm thiểu trong Sổ mối nguy.
- **T2:** Chốt bảng Ngân sách Tính toán & Nhiệt độ toàn hệ thống, đảm bảo còn **dự phòng tối thiểu 20–30% CPU và RAM** ở chế độ tải nặng nhất.
- **T4:** Hoàn thành cột mốc đồ án **CM6**.

### Đánh giá học phần

Khi người chấm kiểm tra bất ngờ rút dây mạng LiDAR, gõ lệnh `kill -9` hạ gục tiến trình SLAM, ép tải nghẽn hai nhân CPU hoặc ngắt sóng Wi-Fi giữa chừng, hệ thống bắt buộc chuyển về đúng trạng thái an toàn đã cam kết trong phạm vi ngân sách độ trễ phản ứng, tự động trích xuất được file hộp đen MCAP ghi lại sự cố, và tuyệt đối không xảy ra bất kỳ chuyển động mất kiểm soát nào.

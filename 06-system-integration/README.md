<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

## M06 — Tích hợp hệ thống, hiệu năng và độ tin cậy

**Thời lượng:** 4 tuần

### Mục tiêu học tập

- Xây dựng stack phần mềm robot có thể tái lập và triển khai được.
- Tích hợp driver phần cứng và node ROS 2 trên máy tính nhúng.
- Đo và cải thiện hiệu năng thời gian thực.
- Cải thiện độ tin cậy, khả năng quan sát và bảo trì.
- Kiểm thử hành vi tự động và dưới lỗi thực tế.

### Chủ đề

#### 6.1 Máy tính nhúng và triển khai

- Nền tảng lớp Jetson và x86: ngân sách CPU, GPU, bộ nhớ, nhiệt và công suất.
- Board support package (ví dụ JetPack) và tương thích với phiên bản OS và ROS 2.
- Tổ chức workspace và package; container so với cài native.
- Dịch vụ systemd, điều phối launch và phụ thuộc khởi động.
- Watchdog và giám sát tiến trình.

#### 6.2 Hiệu năng ROS 2

- Executor và callback group.
- Composable node và giao tiếp intra-process.
- Chọn và tinh chỉnh DDS/RMW (Cyclone DDS, Fast DDS, Zenoh nếu có); discovery trên robot nhiều mạng.
- Truyền message lớn (point cloud, ảnh): zero-copy và nén.
- Profiling và tracing: `ros2_tracing`, `perf`, đo độ trễ đầu-cuối.
- Tăng tốc phần cứng (ví dụ Isaac ROS, nvblox) ☆.

#### 6.3 Tích hợp cảm biến

- Driver LiDAR, camera, IMU và GNSS/RTK.
- Giao diện CAN, serial và Ethernet.
- Đồng bộ thời gian: PTP, trigger phần cứng, chrony.
- Lưu trữ, quản lý phiên bản và kiểm tra hiệu chuẩn khi khởi động.

#### 6.4 Kiến trúc phần mềm

- Ranh giới node và cô lập lỗi.
- Quản lý vòng đời của toàn stack.
- Tham số và profile cấu hình theo từng robot và từng site.
- Chẩn đoán (`diagnostic_updater`, aggregator).
- Chính sách logging và ghi rosbag (ghi theo trigger, xoay vòng).
- Hợp đồng API và tương thích phiên bản.
- Cơ bản về bảo mật: phơi bày mạng, SROS2 ☆.

#### 6.5 Kỹ thuật độ tin cậy

- Trình tự khởi động và tắt.
- Gián đoạn mạng, mất cảm biến, quá tải CPU/GPU, giảm xung do nhiệt, rò rỉ bộ nhớ.
- Phục hồi và hành vi trạng thái an toàn.
- Chèn lỗi (fault injection).

#### 6.6 Kiểm thử và CI

- Unit test (gtest, pytest); `launch_testing` cho integration test.
- Kiểm thử kịch bản trong mô phỏng.
- Regression dựa trên bag với ngưỡng chỉ số (ví dụ ATE không được xấu đi quá `<TBD>`%).
- Hardware-in-the-loop (HIL) ☆.
- Pipeline CI và cache build.

### Lab thực hành

- **LAB-06-01 [P]:** Tạo launch bringup robot hoàn chỉnh.
- **LAB-06-02:** Triển khai stack dưới dạng dịch vụ systemd (hoặc container) quản lý, khởi động theo thứ tự.
- **LAB-06-03:** Chuyển pipeline chính sang composable node; đo độ trễ và CPU trước và sau.
- **LAB-06-04:** Cài đặt chẩn đoán và giám sát sức khỏe cho mọi node quan trọng.
- **LAB-06-05:** Ghi dataset thử nghiệm hiện trường lặp lại được kèm chính sách ghi.
- **LAB-06-06:** Chèn lỗi cảm biến, mạng, quá tải CPU và sập tiến trình; kiểm chứng hành vi đã tài liệu hóa.
- **LAB-06-07:** Tạo kiểm thử regression tự động (mô phỏng + dựa bag) chạy trong CI.

### Sản phẩm bàn giao

- Image phần mềm robot hoặc quy trình cài đặt có thể triển khai.
- Báo cáo ngân sách tính toán và độ trễ trên phần cứng đích.
- Đặc tả khởi động, tắt và phục hồi.
- Dashboard hoặc báo cáo chẩn đoán.
- Bộ kiểm thử hiện trường và regression.

### Hoạt động track

- **T1:** Kiểm chứng phản ứng lỗi với sổ mối nguy.
- **T2:** Ngân sách tính toán cuối cùng; thử nhiệt ở nhiệt độ môi trường tối đa.
- **T4:** Milestone capstone CM6.

### Đánh giá

Hệ thống phải phục hồi có thể dự đoán từ các lỗi không thảm khốc đã định nghĩa, vào trạng thái an toàn khi không thể tiếp tục, và đạt ngân sách độ trễ đã tài liệu hóa trên phần cứng đích.

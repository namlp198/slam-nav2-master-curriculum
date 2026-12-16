<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

## M00 — Toán Học, Cơ Sở Robotics và Nền Tảng ROS 2

**Thời lượng:** 4 tuần (2 tuần đối với lộ trình tăng tốc 32 tuần)

### Mục tiêu học tập

- Thao tác thành thạo với véc-tơ, ma trận, phân rã ma trận, phép quay và biến đổi thuần nhất trong C++ (thư viện Eigen).
- Hiểu sâu các hệ trục tọa độ, quy ước chuẩn REP của ROS và phép biến đổi vật rắn trên nhóm `SO(3)` và `SE(3)`.
- Mô hình hóa động học thuận/nghịch và chỉ ra các nguồn sai số đo hành trình chủ đạo của lớp robot đã chọn.
- Sử dụng thành thạo bộ công cụ ROS 2 (Jazzy/Humble) để xây dựng gói, kiểm tra QoS, xác thực nhãn thời gian (timestamp) và gỡ lỗi cây tọa độ TF2.

### Chủ đề chi tiết

#### 0.1 Đại số tuyến tính

- Véc-tơ, ma trận, chuyển vị, nghịch đảo, định thức, hạng ma trận (rank) và hệ số điều kiện (condition number).
- Trị riêng và véc-tơ riêng; ma trận hiệp phương sai và ma trận thông tin đối xứng xác định dương / bán xác định dương.
- Tính trực giao và điều kiện của ma trận quay hợp lệ ($\det(R) = +1$, $R^\top R = I$).
- Bài toán bình phương tối thiểu tuyến tính và hệ phương trình chuẩn (normal equations); lý do giải trực tiếp phương trình chuẩn dễ gây mất độ chính xác số học.
- Các phép phân rã ma trận trong Eigen: QR, Cholesky (`LLT` / `LDLT`) và Phân rã giá trị suy biến (SVD).
- Ma trận thưa (`Eigen::SparseMatrix`) — bước chuẩn bị cho bộ giải đồ thị nhân tử ở M01.

#### 0.2 Hình học 3D và nhóm Lie (giới thiệu)

- Tọa độ Đề-các và tọa độ thuần nhất (homogeneous coordinates).
- Các cách biểu diễn phép quay: ma trận quay, góc Euler (quy ước yaw-pitch-roll và hiện tượng khóa trục gimbal lock), trục-góc (axis-angle) và quaternion đơn vị (quy ước Hamilton dùng trong ROS và Eigen).
- Các nhóm Lie ma trận: `SO(2)`, `SE(2)`, `SO(3)` và `SE(3)`.
- Ánh xạ mũ và lô-ga-rít ($\exp$, $\log$); ma trận phản đối xứng (skew-symmetric); nhiễu nhỏ trên không gian tiếp tuyến (sẽ đào sâu ở M01).
- Phép hợp thành và nghịch đảo hệ tọa độ ($T_{WB} = T_{WO} T_{OB}$); biến đổi điểm, véc-tơ, vận tốc xoắn (twist) và ma trận hiệp phương sai giữa các hệ quy chiếu cảm biến, thân robot và thế giới.

#### 0.3 Xác suất và ước lượng

- Biến ngẫu nhiên, xác suất đồng thời / có điều kiện, định lý Bayes.
- Phân phối chuẩn nhiều chiều (Multivariate Gaussian): dạng ma trận hiệp phương sai (covariance) so với dạng ma trận thông tin (information).
- Nhiễu quá trình (process noise) và nhiễu đo lường (measurement noise).
- Ước lượng Hợp lý Cực đại (ML) và Ước lượng Hậu nghiệm Cực đại (MAP).
- Lan truyền độ bất định qua hàm phi tuyến bằng xấp xỉ bậc nhất (ma trận Jacobi) và biến đổi Unscented.

#### 0.4 Mô hình chuyển động robot

- Động học vi sai hai bánh (`P-DD`).
- Động học trượt quay (`P-SS`) và sự dịch chuyển Tâm quay Tức thời (ICR) do trượt ngang.
- Mô hình xe đạp Ackermann (`P-AK`), điểm tham chiếu đặt tại tâm cầu sau so với trọng tâm, và bán kính quay vòng tối thiểu.
- Động học con lăn bánh mecanum và bánh omni (`P-OM`).
- Mô hình hóa robot có chân (`P-LG`) ở ranh giới tầng điều hướng dưới dạng đế phẳng toàn hướng có giới hạn vận tốc phụ thuộc dáng đi và độ lệch tư thế thân.
- Tích phân suy diễn vị trí (Dead reckoning): tích phân Euler so với tích phân cung tròn chính xác / Runge-Kutta; phân biệt sai số hệ thống (lệch đường kính bánh, lệch chiều rộng cơ sở) và sai số ngẫu nhiên (trượt bánh, xóc địa hình).
- Xây dựng mô hình phát triển ma trận hiệp phương sai 6 bậc tự do / 3 bậc tự do sát thực tế cho từng lớp cơ cấu di chuyển.

#### 0.5 Quy ước frame

- Chuẩn REP-103 (đơn vị đo SI và quy ước bàn tay phải: trục `x` hướng tới trước, `y` sang trái, `z` hướng lên trên cho hệ tọa độ gắn liền thân).
- Chuẩn REP-105 (phân cấp cây tọa độ `earth` → `map` → `odom` → `base_link` / `base_footprint`).
- Chuẩn REP-145 (quy ước dữ liệu cảm biến IMU và dấu của gia tốc trọng trường giữa các trình điều khiển).
- Sự khác biệt giữa hệ tọa độ quang học của camera (`z` hướng ra trước, `x` sang phải, `y` hướng xuống) và hệ tọa độ thân/LiDAR; hệ tọa độ địa phương ENU (Đông-Bắc-Lên) so với NED (Bắc-Đông-Xuống).

#### 0.6 Nền tảng ROS 2

- Node, topic, service, action, parameter và hệ thống `ros2 launch` (viết launch file bằng Python kết hợp nạp cấu hình YAML).
- Khác biệt giữa `TwistStamped` và `Twist` truyền thống (Nav2 trên Jazzy cho phép bật qua `enable_stamped_cmd_vel`; từ Kilted là mặc định).
- Cấu hình Chất lượng Dịch vụ DDS (QoS): `SensorDataQoS` (Best Effort) so với `Reliable` và cách bắt bệnh không nhận được dữ liệu ngầm do lệch QoS.
- Quản lý thời gian: thời gian hệ thống (wall time), thời gian ROS, cờ `use_sim_time`, và lỗi lệch đồng hồ.
- Kiến trúc TF2: `/tf` động so với `/tf_static`, bộ đệm tra cứu (buffer lookup), ngoại lệ ngoại suy thời gian và độ trễ biến đổi tọa độ.
- Các gói thông điệp chuẩn: `sensor_msgs`, `geometry_msgs`, `nav_msgs`, `diagnostic_msgs`.
- Ghi phát dữ liệu với `rosbag2` định dạng **MCAP**, trực quan hóa bằng RViz2, Foxglove Studio và bộ công cụ dòng lệnh.
- Mô hình hóa robot với URDF/`xacro` và `robot_state_publisher`.

### Bài thực hành Lab

- **LAB-00-01:** Cài đặt thư viện phép biến đổi vật rắn 2D/3D (`SE(2)`/`SE(3)`) và lan truyền hiệp phương sai bậc nhất bằng C++17 với Eigen + bộ kiểm thử `gtest` *(tích lũy vào Dự án P01)*.
- **LAB-00-02:** Viết hàm chuyển đổi qua lại giữa góc Euler, quaternion đơn vị và ma trận quay; viết test minh họa hiện tượng khóa trục gimbal lock và tính chất phủ kép của quaternion ($q$ và $-q$ biểu diễn cùng một phép quay) *(tích lũy vào Dự án P01)*.
- **LAB-00-03 [P]:** Cài đặt bộ tích phân dead-reckoning (so sánh cung tròn chính xác với Euler) cho Hồ sơ Nền tảng chính của bạn và so sánh độ trôi quỹ đạo dưới nhiễu tổng hợp với một lớp cơ cấu di chuyển thứ hai *(tích lũy vào Dự án P01)*.
- **LAB-00-04 [P]:** Viết mô hình `xacro`/URDF mô-đun hóa cho robot của bạn với hình học va chạm/footprint chính xác và đầy đủ các khung tọa độ cảm biến (gồm cả khung quang học camera); kiểm tra cây TF bằng `tf2_tools` *(tích lũy vào Dự án P02)*.
- **LAB-00-05:** Thu và phát lại đồng bộ các topic IMU, odometry và đám mây điểm 3D bằng `rosbag2` (định dạng MCAP) *(tích lũy vào Dự án P02)*.
- **LAB-00-06:** Viết node/kịch bản chẩn đoán cảm biến tự động kiểm tra nhãn thời gian, `frame_id`, tính tương thích QoS và tần số bản tin; phát hiện chính xác một lỗi lệch QoS và một lỗi trễ đồng hồ 150 ms được cố tình tiêm vào *(tích lũy vào Dự án P02)*.

### Sản phẩm bàn giao (Deliverables)

- Bản đặc tả Hồ sơ Nền tảng (`platform/profile-sheet.md` & `platform/profile.yaml`) phiên bản 1, khai báo rõ `Mode H` hoặc `Mode S`.
- Tài liệu tham chiếu hệ trục tọa độ của robot (kèm bảng chuỗi biến đổi và sơ đồ hình học).
- Hoàn thành Dự án **P01** (Bộ công cụ Biến đổi Tọa độ & Động học) và Dự án **P02** (Mô hình Robot ROS 2 & Bộ công cụ Kiểm tra Cảm biến).

### Hoạt động theo Mạch xuyên suốt

- **T1:** Khởi tạo Sổ đăng ký mối nguy `tracks/t1-safety/hazard-log.md` với các mối nguy vật lý cơ bản (va chạm, rơi bậc thềm/lật xe, kẹp cơ khí, sự cố pin/điện, trôi lệnh vận tốc).
- **T4:** Hoàn thành cột mốc đồ án **CM0**.

### Đánh giá học phần

Người học phải tính toán đúng — cả giải tay trên giấy lẫn bằng mã C++ Eigen có unit test — phép biến đổi thuần nhất từ một khung camera quang học hoặc LiDAR gắn nghiêng bất kỳ về `base_link`, đồng thời giải thích rõ nguồn sai số odometry vật lý lớn nhất trên lớp robot của mình.

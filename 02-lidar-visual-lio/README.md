<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

## M02 — LiDAR SLAM, Visual SLAM và LiDAR-Inertial Odometry (LIO)

**Thời lượng:** 5 tuần

### Mục tiêu học tập

- Hiểu rõ mô hình đo lường vật lý và các nhiễu thực tế của LiDAR 2D/3D, camera và IMU MEMS.
- Phân tích mã nguồn, cấu hình và gỡ lỗi các hệ thống SLAM LiDAR 2D, 3D LIO và Visual/Visual-Inertial SLAM mã nguồn mở hàng đầu trên ROS 2.
- Khởi tạo cảm biến thật trên máy tính mục tiêu (`Mode H`) hoặc phát lại log phần cứng thô đa cảm biến (`Mode S`) với đồng bộ thời gian và hiệu chuẩn ngoại đã được kiểm chứng.
- Xử lý triệt để các biến dạng dữ liệu do thân và chuyển động robot gây ra (méo quét do chuyển động, tia đập vào thân robot, rung chấn xích/bước chân, chúi/nghiêng thân động).
- Đánh giá so sánh các thuật toán lập bản đồ và odometry một cách khách quan bằng `evo` (ATE/RPE), chỉ số chất lượng hình học bản đồ và đo tải CPU/RAM.

### Chủ đề chi tiết

#### 2.1 Cơ bản về LiDAR

- Nguyên lý đo thời gian bay (ToF) và FMCW; cơ cấu quét quay cơ khí so với bán dẫn MEMS và quét lăng kính không lặp lại (VD: Livox Mid-360).
- Tầm đo, độ phân giải góc, trường nhìn (FOV), tần số quét, khoảng cách mù tối thiểu và phản xạ đa hồi âm (multi-echo).
- Cấu trúc bộ nhớ bản tin `PointCloud2`: các trường dữ liệu tùy chỉnh, chỉ số vòng tia (`ring`), cường độ phản xạ (`intensity`), và **nhãn thời gian tương đối của từng điểm** (điều kiện sống còn để khử méo chuyển động).
- Hiện tượng méo đám mây điểm khi robot di chuyển/quay trong lúc quét và phương pháp khử méo (deskewing) dùng vận tốc không đổi so với tích phân liên tục từ IMU.
- Các yếu tố môi trường gây suy giảm: mưa lớn, bụi mù, khói/hơi nước, biển phản quang mạnh, vách kính trong suốt, bề mặt đen hấp thụ tia và cỏ cao.

#### 2.2 Ảnh hưởng của nền tảng lên cảm biến

- Thiết kế gá đặt cơ khí: chiều cao gá đặt so với khoảng cách tia chạm đất gần nhất, góc chúc đầu cảm biến, đệm giảm chấn cao su, tản nhiệt thân LiDAR và cố định dây cáp chống đứt ngầm.
- Nhiễu động học theo từng lớp robot: chúi đầu khi phanh gấp (`P-DD`/`P-AK`), rung tần số cao liên tục kèm trượt ngang (`P-SS`), và dao động pitch/roll/nhấp nhô theo nhịp bước chạy (`P-LG`).
- Hiệu chuẩn ngoại tĩnh (`tf_static`) so với hiệu chuẩn ngoại động (nhún giảm xóc hoặc thân robot 4 chân chủ động nghiêng/xoay qua `joint_states`).
- Lọc tự thân (Self-filtering): cắt bỏ toàn bộ các điểm LiDAR bắn trúng anten, khung bảo vệ, chân robot hoặc gầm xe trước khi đưa vào SLAM và costmap.

#### 2.3 Visual SLAM

- Mô hình chiếu camera lỗ kim (pinhole + méo xuyên tâm/tiếp tuyến) và mắt cá (equidistant fisheye); biến dạng màn trập cuốn (rolling shutter) so với màn trập toàn cục (global shutter) trên robot rung mạnh.
- Hiệu chuẩn nội tham số camera và hiệu chuẩn ngoại camera-IMU / stereo (quy trình Kalibr).
- Odometry thị giác dựa trên đặc trưng (ORB, SuperPoint) so với phương pháp trắc quang trực tiếp (direct methods); lọc ngoại lai hình học bằng RANSAC.
- Sự mơ hồ tỷ lệ kích thước (scale ambiguity) của camera đơn; tốc độ tăng sai số chiều sâu stereo theo bình phương khoảng cách ($\sigma_z \propto z^2 / (f \cdot b)$); giới hạn thực tế của camera chiều sâu RGB-D chủ động ngoài trời (lóa nắng mặt trời, tầm đo hiệu dụng chỉ đạt 3–5 m).
- Tính quan sát được của VIO: khôi phục tỷ lệ thực và hướng trọng trường khi có đủ kích thích gia tốc (và suy biến khi xe chạy thẳng đều không gia tốc).

#### 2.4 LiDAR SLAM

- Đăng ký quét-với-quét (scan-to-scan) so với quét-với-bản-đồ-con (scan-to-submap).
- Trích xuất đặc trưng cạnh/mặt phẳng (họ LOAM) so với đăng ký trực tiếp toàn bộ điểm thô (FAST-LIO2, KISS-ICP).
- Đóng vòng toàn cục và nhận diện địa điểm đã qua (Scan Context, BoW3D, mô tả hình học/cường độ) kết hợp tối ưu đồ thị tư thế phía sau.

#### 2.5 LiDAR-inertial odometry (LIO)

- Kiến trúc LIO kết hợp lỏng (loosely coupled) so với kết hợp chặt (tightly coupled).
- So sánh hai trường phái chủ đạo: Lọc Kalman trạng thái sai số lặp dùng cây KD tăng trưởng (`FAST-LIO2` / `Point-LIO`) và Làm trơn đồ thị nhân tử theo khung khóa (`LIO-SAM` / `GLIM`).
- Hiệu chuẩn ngoại tham số không gian và độ lệch thời gian LiDAR-IMU (có bia chuẩn và không cần bia chuẩn như `LI-Init`).
- Đồng bộ thời gian phần cứng: chuẩn IEEE 1588 PTP, xung PPS/GPRMC so với rủi ro gắn nhãn thời gian bằng phần mềm khi gói tin tới hệ điều hành.
- Phát hiện suy biến thời gian thực và khái niệm chuyển đổi dự phòng đa phương thức.

#### 2.6 Phương pháp đánh giá (cùng T3)

- Sai số Quỹ đạo Tuyệt đối (**ATE**) và Sai số Tư thế Tương đối (**RPE** tính trên mỗi mét hoặc mỗi 100 m).
- Căn chỉnh quỹ đạo trên `SE(3)` (phép căn chỉnh cứng Umeyama) so với `Sim(3)` (chỉ được phép dùng cho camera đơn mục không có tỷ lệ) và dung sai khớp nhãn thời gian trong công cụ `evo`.
- Đánh giá chất lượng hình học bản đồ: khoảng cách đám mây-đến-đám mây so với bản quét laser mặt đất chuẩn (TLS), đo độ dày "tường kép" trên các bức tường phẳng, và độ lệch độ cao Z khi khép kín vòng lặp lớn.
- Chỉ số tài nguyên thực thi: độ trễ xử lý mỗi chu kỳ quét (trung bình, P95, cực đại so với chu kỳ quét 100 ms / 50 ms), phần trăm nhân CPU và xu hướng tăng bộ nhớ RAM theo thời gian.

#### 2.7 Các hệ thống tham chiếu cần nghiên cứu

| Hệ thống | Phương thức & Thuật toán | Vai trò trong khóa học | Trạng thái trên ROS 2 Jazzy / Humble & Lưu ý kỹ thuật |
|---|---|---|---|
| **SLAM Toolbox** | Đồ thị tư thế LiDAR 2D | **Cốt lõi** (Chuẩn cơ sở 2D) | Có sẵn gói nhị phân `apt` chính thức trên cả Humble & Jazzy; hỗ trợ chế độ lập bản đồ dài hạn và định vị thuần túy |
| **KISS-ICP** | Odometry thuần LiDAR 3D (ICP điểm-điểm thích nghi) | **Cốt lõi** (Chuẩn đối chiếu 3D) | Wrapper ROS 2 chính thức rất sạch; không phụ thuộc loại LiDAR, ít tham số, lý tưởng để làm mốc so sánh cơ sở |
| **FAST-LIO2** | LIO 3D kết hợp chặt (IEKF + `ikd-Tree`) | **Cốt lõi** (3D LIO chủ lực) | Dùng bản port ROS 2 đang được bảo trì tốt (VD: `Ericsii/FAST_LIO_ROS2` hoặc nhánh đã kiểm chứng trên Jazzy); kiểm tra kỹ định dạng timestamp từng điểm của LiDAR |
| **LIO-SAM** | Đồ thị nhân tử LIO + GPS + Đóng vòng (GTSAM) | **Cốt lõi** (Nghiên cứu đồ thị nhân tử) | Có nhánh `ros2`; yêu cầu IMU xuất góc hướng 9 trục (hoặc bộ lọc hướng ngoài) kèm trường `ring` và timestamp điểm |
| **GLIM** | Đồ thị nhân tử 3D LIO tăng tốc GPU/CPU | **Mở rộng ☆** (Ứng viên sản phẩm hiện đại) | Hỗ trợ ROS 2 bản địa (Humble/Jazzy), chạy tốt với cả LiDAR quay lẫn quét không lặp, hỗ trợ ghép bản đồ đa phiên |
| **RTAB-Map** | SLAM đồ thị đa cảm biến RGB-D / Stereo / LiDAR | **Mở rộng ☆** | Có gói ROS 2 chính thức; nền tảng tốt để thử nghiệm kết hợp thị giác + LiDAR |
| **Point-LIO / DLIO / FAST-LIVO2** | LIO & LIVO tốc độ cao cho chuyển động gắt | **Mở rộng ☆** | Rất hữu ích cho xe xích rung mạnh (`P-SS`) hoặc robot 4 chân chuyển động nhanh (`P-LG`); cần khóa rõ mã commit bản ROS 2 |
| **ORB-SLAM3 / OpenVINS** | Odometry & SLAM Thị giác / Thị giác - Quán tính | **Mở rộng ☆** | OpenVINS hỗ trợ ROS 2 và tài liệu kiểm định tính nhất quán rất tốt; ORB-SLAM3 dùng qua wrapper ROS 2 của cộng đồng |

> [!TIP]
> Không bao giờ mặc định một kho mã SLAM học thuật sẽ biên dịch trơn tru qua các phiên bản CMake / PCL / GTSAM khác nhau trên Ubuntu 24.04. Luôn ghi cứng mã `commit hash` và đóng gói Dockerfile hoặc lưu file patch biên dịch tại `02-lidar-visual-lio/configs/`.

### Bài thực hành Lab

- **LAB-02-01:** Viết công cụ kiểm tra cấu trúc bản tin `PointCloud2`: liệt kê các trường bộ nhớ, chỉ số tia `ring`, tỷ lệ điểm `NaN`, và đơn vị nhãn thời gian từng điểm (giây, nano-giây hay mẹo nhét vào trường `curvature`) *(tích lũy vào Dự án P05)*.
- **LAB-02-02:** Hiệu chuẩn nội tham số một camera và kiểm chứng sai số chiếu lại (reprojection RMSE) tới tận rìa ảnh.
- **LAB-02-03:** Chạy `slam_toolbox` trên dữ liệu 2D trong nhà (hoặc chiếu từ 3D xuống 2D qua `pointcloud_to_laserscan`), thực hiện đóng vòng, lưu và nạp lại đồ thị tư thế cùng bản đồ lưới.
- **LAB-02-04:** Chạy đối sánh `KISS-ICP` và `FAST-LIO2` trên 2 chuỗi dữ liệu công khai có ground truth chuẩn (1 chuỗi trong nhà/khuôn viên có cấu trúc rõ và 1 chuỗi môi trường suy biến/không cấu trúc từ Newer College, Hilti hoặc M2DGR); tính ATE/RPE bằng `evo` và đo độ trễ xử lý từng khung quét *(hoàn tất Dự án P04 & tích lũy vào P05)*.
- **LAB-02-05 [P]:** *Mode H:* Khởi tạo trình điều khiển LiDAR 3D và IMU thật trên máy tính mục tiêu (T2), cấu hình đồng bộ PTP/thời gian, hiệu chuẩn ngoại LiDAR-IMU và thiết lập bộ lọc tự thân (self-filter). *Mode S:* Xác thực cây TF ngoại tham số, lọc tự thân và độ lệch nhãn thời gian trên một rosbag phần cứng thô khớp Hồ sơ Nền tảng + cảm biến mô phỏng Gazebo Harmonic *(tích lũy vào Dự án P05)*.
- **LAB-02-06 [P]:** Thu một tập dữ liệu nhiều vòng lặp trên robot thật (`Mode H`) hoặc tuyển chọn một chuỗi thực địa thô + một chuỗi Gazebo tương ứng (`Mode S`); so sánh ít nhất hai thuật toán 3D qua tối thiểu 3 lượt chạy với đầy đủ số liệu ATE/RPE, độ dày tường phẳng và tải CPU/RAM *(hoàn tất Dự án P05)*.
- **LAB-02-07 [P]:** Thử tải độ bền của LIO dưới các nhiễu động học đặc thù: phanh gấp & vào cua gắt (`P-DD`/`P-AK`), xoay trượt tại chỗ tốc độ cao (`P-SS`), chuyển dáng đi & chúi nghiêng thân (`P-LG`), che khuất một phần cảm biến; bật/tắt tính năng deskewing để định lượng mức độ biến dạng bản đồ.
- **LAB-02-08 ☆:** Ghi nhận trị riêng nhỏ nhất / hệ số điều kiện của ma trận Hessian đăng ký khi đi qua hành lang dài hoặc sân trống để phát cờ cảnh báo suy biến hình học trực tuyến.

### Sản phẩm bàn giao

- Báo cáo Hiệu chuẩn & Đồng bộ Cảm biến (nội tham số, ngoại tham số LiDAR-IMU, độ trễ thời gian, đồ thị phần dư và hình hộp lọc tự thân).
- Hoàn thành Dự án **P04** (Benchmark Đăng ký Đám mây điểm) và Dự án **P05** (Dây chuyền Lập bản đồ LiDAR-Quán tính Tái lập được & Báo cáo Định lượng).

### Hoạt động theo Mạch xuyên suốt

- **T2:** Trình điều khiển cảm biến + tiền xử lý chạy ổn định, điền dòng số liệu đo CPU/RAM thực tế đầu tiên vào bảng Ngân sách Tính toán.
- **T3:** Khởi tạo danh mục tập dữ liệu (`datasets/catalogue.yaml`); chốt phương pháp thu Ground Truth cho trong nhà và ngoài trời.
- **T4:** Hoàn thành cột mốc đồ án **CM2**.

### Đánh giá học phần

Khi được giao một bản đồ 3D bị lỗi (VD: tường bị nhòe thành hai lớp khi xe rẽ, mặt đất bị uốn cong hình quả chuối theo trục Z, hoặc vị trí nhảy bậc trong hành lang), người học phải khoanh vùng có hệ thống nguyên nhân gốc rễ nằm ở sai góc hiệu chuẩn ngoại, lệch đồng hồ, thiếu khử méo chuyển động, bão hòa/rung IMU, điểm bắn vào thân xe hay suy biến hình học — và chứng minh hiệu quả khắc phục bằng số liệu trước/sau.

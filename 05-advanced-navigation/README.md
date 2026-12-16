<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

## M05 — Điều Hướng Nâng Cao: Địa Hình 2.5D, Ngoài Trời và Quản Lý Nhiệm Vụ

**Thời lượng:** 5 tuần

### Mục tiêu học tập

- Điều hướng an toàn trong môi trường có vật cản động, đường dốc, mặt nền gồ ghề và bán cấu trúc cả trong nhà lẫn ngoài trời.
- Biểu diễn hình học địa hình 2.5D vượt khỏi giới hạn của lưới chiếm chỗ 2D phẳng và tích hợp chi phí vượt địa hình theo từng lớp cơ cấu di chuyển vào Nav2.
- Phân tích vật lý hình học của **chướng ngại âm (negative obstacles)** như hố sâu, bậc thềm sụt, mép sàn bốc dỡ hàng, miệng cầu thang đi xuống và cài đặt thuật toán phát hiện tin cậy trong tầm quãng đường phanh.
- Xử lý các tình huống biên ngoài trời như cỏ cao mềm, vũng nước và bề mặt phản xạ (kèm chuyên đề mở rộng Khả năng vượt địa hình ngữ nghĩa ☆).
- Xây dựng **Bộ thực thi Nhiệm vụ (Mission Execution Engine)** tất định, bền vững qua khởi động lại, có phân tầng phục hồi và cơ chế báo cáo người vận hành.

### Chủ đề chi tiết

#### 5.1 Xử lý chướng ngại động

- Độ trễ xóa vết vật cản trên costmap (`STVL` / suy giảm voxel 3D theo thời gian so với dò tia 2D truyền thống).
- Nguyên lý gom cụm đối tượng (clustering), bám vết đa mục tiêu (Kalman/IMM vận tốc không đổi) và ước lượng Thời gian tới Va chạm (TTC).
- Đường bao dừng phụ thuộc vận tốc: ràng buộc chặt tốc độ hành trình tối đa cho phép $v_{\max}$ vào tầm nhìn thông thoáng thực tế của cảm biến $d_{\text{sight}}$.

#### 5.2 Biểu diễn địa hình

- Giới hạn chí mạng của phép chiếu lưới 2D trên đường dốc: lý do một tia quét laser phẳng hoặc bộ lọc cắt ngưỡng độ cao Z đơn giản lại biến một con dốc thoai thoải robot leo tốt thành một "bức tường vật cản chết"!
- Phân tách mặt đất 3D tốc độ cao (VD: mô hình chia vùng đồng tâm như `Patchwork++`, khớp mặt phẳng RANSAC, lọc hình thái học).
- **Bản đồ Độ cao 2.5D quy tâm theo robot (`grid_map`):** cấu trúc lưới đa lớp lưu độ cao trung bình $h$, phương sai $\sigma_h^2$, véc-tơ pháp tuyến bề mặt $\mathbf{n}$, góc dốc cục bộ $\theta$, độ nhám (roughness) và chiều cao bậc chênh $\Delta h$.
- Tổng hợp điểm chi phí vượt địa hình: kết hợp độ dốc, bậc cao, độ nhám và độ tin cậy quan sát thành dải chi phí liên tục `[0..252]` phân biệt rõ với `LETHAL_OBSTACLE (254)` và vùng chưa có dữ liệu `NO_INFORMATION (255)`.

#### 5.3 Chướng ngại âm và bề mặt khó

- Các mối nguy âm điển hình: miệng cống hở, gờ vỉa hè sụt, mép cầu nâng kho hàng (loading dock), miệng cầu thang đi xuống, rãnh thoát nước.
- **Vật lý Hình học Khe hở Tia quét:** Cảm biến cao $H$ nhìn một miệng hố ở khoảng cách ngang $D$ có góc chúc tia $\alpha = \arctan(H/D)$. Với hố rộng $W$, góc nhìn đứng mà miệng hố chiếm chỉ cỡ $\Delta\alpha \approx H \cdot W / \big(D (D + W)\big)$; với hố sâu $h_{p}$, mép gần che một đoạn đáy dài $\ell \approx D \cdot h_{p} / H$. Vì vậy **ở khoảng cách xa ($D \gg H$), ngay cả một hố nguy hiểm cũng chỉ chiếm một góc nhìn đứng gần bằng không** và có thể lọt giữa hai vòng tia.
- Thiết lập **vận tốc tiếp cận an toàn tối đa đối với chướng ngại âm** $v_{\max,\text{neg}}$ sao cho tổng quãng đường dừng $d_{\text{stop}}(v_{\max,\text{neg}}) < D_{\text{detect,min}}$.
- Các bề mặt gây nhiễu cảm biến: tường kính, sàn ướt bóng gương, hàng rào lưới thép mảnh, vũng nước nông và đám cỏ cao mềm.

##### Khả năng vượt địa hình ngữ nghĩa & thị giác ☆

- Thuần túy hình học đám mây điểm LiDAR 3D không thể phân biệt chắc chắn giữa **đám cỏ mềm cao 30 cm** (xe `P-SS`, `P-AK`, `P-LG` đi qua bình thường) với **trụ bê tông cao 30 cm** (va chạm cứng nguy hiểm), cũng như không nhận biết được vũng nước bùn hay mặt băng trơn.
- Phép chiếu mặt nạ phân vùng ngữ nghĩa ảnh màu RGB (VD: phân lớp `đường nhựa/vỉa hè`, `cỏ/bụi cây mềm`, `nước/bùn`, `vật cản cứng` qua mô hình nhẹ ONNX/TensorRT) lên điểm LiDAR 3D hoặc ô lưới `grid_map` để điều chỉnh chi phí vật cản hình học và giới hạn tốc độ theo độ bám bề mặt.

#### 5.4 Nối địa hình với Nav2

- Viết plugin C++ tùy chỉnh **`TraversabilityLayer` (`nav2_costmap_2d::Layer`)** đăng ký đọc `grid_map_msgs/msg/GridMap` (hoặc lưới chi phí tiền xử lý) để ghi trực tiếp chi phí địa hình phân bậc + đánh dấu hố sụt chết người (`LETHAL`) vào `local_costmap` (và tùy chọn `global_costmap`).
- Điều tiết tốc độ động theo loại địa hình (xuất bản tin `nav2_msgs/msg/SpeedLimit` hoặc yêu cầu đổi chế độ sang Motion Command Adapter khi leo dốc / qua nền xóc).
- Giới hạn kiến trúc của costmap vô hướng `SE(2)` (VD: ràng buộc độ dốc có hướng — leo thẳng lên dốc $15^\circ$ thì an toàn, nhưng đi ngang sườn dốc $15^\circ$ lại có nguy cơ lật ngang) và cách xử lý chi phí phụ thuộc góc hướng trong `SmacPlannerLattice` / hàm chấm điểm của `MPPI`.

#### 5.5 Khả năng vượt địa hình theo lớp chuyển động

| Hồ sơ | Ràng buộc Địa hình & Hình học Trọng yếu |
|---|---|
| **P-DD / P-OM** | Ngưỡng vượt bậc thềm rất nhỏ (`1–3 cm`), nhạy cảm với khe rãnh sàn/dây cáp (nhất là con lăn bánh mecanum) và sàn trơn ướt; góc dốc an toàn thường giới hạn `≤ 5°–10°` |
| **P-SS** | Vượt chướng ngại gờ cao và leo dốc lớn tốt (`15°–25°+`), bám đất mềm tốt; nhưng xoay trượt trên nền bê tông/nhựa đường nhám tiêu tốn dòng động cơ cực lớn và cày hỏng mặt sàn/dải xích |
| **P-AK** | Bị khống chế bởi khoảng sáng gầm và góc vượt đỉnh dốc (breakover angle); nguy cơ lật ngang khi đi xiên sườn dốc; không thể xoay tại chỗ để thoát khỏi bẫy địa hình cụt |
| **P-LG** | Bước qua được bậc thềm/vỉa hè (`10–20 cm` tùy cỡ robot/dáng đi) và nền đá lổn nhổn; bắt buộc chuyển đổi dáng đi & trần tốc độ theo địa hình (dáng leo dốc/quan sát so với chạy trot nhanh) và đảm bảo diện tích đặt chân ổn định; cầu thang nằm ngoài phạm vi chuẩn trừ khi hãng hỗ trợ chế độ leo thang chuyên biệt ☆ |

#### 5.6 Điều hướng ngoài trời

- Định tuyến toàn cục ngoài trời: đồ thị điểm đường (waypoint graphs / hành lang Nav2 Route Server), hàng rào địa lý ảo (`keepout_filter`) và tránh vật cản 3D cục bộ bên trong hành lang lộ trình.
- Kết nối xuyên suốt các trạng thái Chất lượng GNSS ở M04 (`G0`–`G3`) vào luồng thực thi nhiệm vụ ngoài trời.
#### 5.7 Thực thi nhiệm vụ

- **Máy Trạng thái Nhiệm vụ Tường minh** (`IDLE` → `VALIDATING` → `EXECUTING_LEG` → `PAUSED` → `RECOVERING` → `RETURNING_HOME` → `SAFE_HOLD` / `ABORTED` / `COMPLETED`):
  - Ngữ nghĩa nhiệm vụ chuỗi điểm và tuần tra lặp vòng liên tục.
  - Xử lý tất định các lệnh `Pause` (Tạm dừng), `Resume` (Tiếp tục), `Cancel` (Hủy) và `Return-to-Home` (Quay về trạm).
  - Lưu bền trạng thái qua sự cố sập tiến trình / khởi động lại (ghi checkpoint mã nhiệm vụ và chặng hiện tại xuống ổ cứng / SQLite).
  - Phân tầng tự phục hồi cấp nhiệm vụ so với leo thang báo người vận hành.
  - Giám sát dự trữ năng lượng pin và tự động quay về đế sạc khi chạm ngưỡng SOC thấp ☆.

#### Các gói ROS 2 Tham chiếu cho Địa hình & Khả năng Vượt địa hình

| Gói phần mềm | Vai trò | Mức độ sẵn sàng trên ROS 2 Jazzy / Humble & Lưu ý tích hợp |
|---|---|---|
| **`grid_map` (`ANYbotics/grid_map`)** | Cấu trúc dữ liệu lưới đa lớp 2.5D cốt lõi & plugin hiển thị RViz | Có sẵn gói chính thức `ros-<distro>-grid-map` trên cả Humble & Jazzy; nền tảng chuẩn cho `LAB-05-02..04` |
| **`Patchwork++` (`url-kaist/patchwork-plusplus-ros`)** | Phân tách mặt đất LiDAR 3D tốc độ cao bằng C++ | Wrapper ROS 2 sạch (tương thích `humble`/`jazzy`), tốn rất ít CPU (< 5–10 ms/quét), xử lý mặt dốc tốt |
| **`elevation_mapping_cupy`** | Lập bản đồ độ cao & khả năng vượt địa hình 2.5D tăng tốc GPU | Hiệu năng cao trên GPU Jetson/NVIDIA; đã có bản port ROS 2 — **khuyên chạy trong container/venv cô lập** để tránh xung đột phiên bản CuPy/CUDA/Python |
| **`nvblox` (`NVIDIA-ISAAC-ROS/nvblox`) ☆** | Tái tạo bề mặt 3D TSDF/ESDF trên GPU & plugin costmap Nav2 | Đạt chuẩn sản phẩm trên Jetson Orin + Isaac ROS (cần đối chiếu kỹ bảng tương thích JetPack / Ubuntu / ROS 2 trước khi chốt) |

### Bài thực hành Lab

- **LAB-05-01:** Thử nghiệm các kịch bản người đi bộ / xe khác cắt ngang trong mô phỏng; kiểm chứng vùng giảm tốc/dừng theo TTC và đo khoảng cách an toàn động nhỏ nhất.
- **LAB-05-02:** Tạo bản đồ độ cao 2.5D (`grid_map` + đầu vào LiDAR 3D/camera chiều sâu + ước lượng mặt đất/độ dốc) trên môi trường có sàn phẳng, đường dốc hợp lệ, dốc đứng vượt ngưỡng cấm và các bậc thềm *(tích lũy vào Dự án P10)*.
- **LAB-05-03:** Tính toán các lớp chỉ số vượt địa hình (độ dốc, chiều cao bậc, độ nhám, độ tin cậy vùng khuất) hiệu chỉnh đúng theo ngưỡng cơ học của Hồ sơ Nền tảng *(tích lũy vào Dự án P10)*.
- **LAB-05-04 [P]:** Cài đặt và nạp plugin C++ **`TraversabilityLayer`** vào Nav2; chứng minh trong thế giới thử nghiệm đa lối đi rằng robot **chủ động leo qua con dốc $8^\circ$ hợp lệ** (mà tia quét 2D thông thường chặn nhầm là tường), **từ chối đi vào dốc đứng $22^\circ$ nguy hiểm** và **vòng tránh gờ vỉa hè cao** *(hoàn tất Dự án P10)*.
- **LAB-05-05:** Xây dựng và kiểm thử **bộ phát hiện chướng ngại âm (hố sụt / mép vực)** dựa trên hình học gá đặt cảm biến & phân tích khoảng trống tia quét; đo tầm phát hiện tin cậy tối đa $D_{\text{detect}}$, tính ra trần vận tốc tiếp cận an toàn $v_{\max,\text{neg}}$, và chứng minh robot phanh dừng an toàn trước mép sàn kho hàng *(tích lũy vào Dự án P10)*.
- **LAB-05-06:** Chạy trọn vẹn một nhiệm vụ lộ trình ngoài trời có hàng rào địa lý trong khi tiêm kịch bản suy giảm RTK `G0 → G1 → G2 → G3` của M04; kiểm chứng tự động bóp tốc độ, đếm Ngân sách Trôi và dừng giữ an toàn *(hoàn tất tích hợp Dự án P09 & tích lũy vào P11)*.
- **LAB-05-07:** Cài đặt máy trạng thái **Mission Execution Engine** hỗ trợ `Pause`, `Resume`, `Cancel`, `Return-to-Home`, đếm vòng lặp và khôi phục trạng thái sau khi khởi động lại tiến trình; kiểm chứng mọi nhánh chuyển trạng thái bằng bộ kiểm thử tích hợp tự động *(hoàn tất Dự án P11)*.
- **LAB-05-08 ☆:** Bổ sung một trong hai tính năng nâng cao: (a) giám sát ngưỡng pin dự trữ tự động kích hoạt `Return-to-Dock` (`opennav_docking`), hoặc (b) chiếu phân vùng ngữ nghĩa camera để cho phép đi xuyên qua cỏ mềm giả vật cản.

### Sản phẩm bàn giao

- Dự án **P10** (Gói Plugin Nav2 Địa hình 2.5D & Chướng ngại âm + Bản chứng minh Tầm phát hiện so với Quãng đường phanh).
- Dự án **P11** (Bộ thực thi Nhiệm vụ Bền vững, Đặc tả Chuyển trạng thái & Ma trận Phục hồi Lỗi).

### Hoạt động theo Mạch xuyên suốt

- **T1:** Cập nhật Sổ đăng ký mối nguy với rủi ro lật/trượt trên dốc, giới hạn tốc độ chống rơi hố chướng ngại âm và vật cản cứng ẩn trong cỏ cao.
- **T2:** Đo tải CPU/GPU của khâu lập bản đồ địa hình 2.5D trên phần cứng mục tiêu; chốt phương án phân tải chạy trên CPU hay GPU.
- **T4:** Hoàn thành cột mốc đồ án **CM5**.

### Đánh giá học phần

Người học phải chứng minh rõ vì sao tầng vật cản 2D mặc định của Nav2 thất bại kép — vừa báo giả trên dốc thoai thoải (false positive), vừa bỏ lọt hố sụt chết người (false negative); tính đúng trần vận tốc giới hạn bởi góc chúc cảm biến và gia tốc phanh; đồng thời chỉ rõ những điều kiện ngoại cảnh (VD: cỏ dại mọc che miệng rãnh, hố ngập đầy nước phẳng) khiến phương pháp hình học không còn phát hiện được chướng ngại âm.

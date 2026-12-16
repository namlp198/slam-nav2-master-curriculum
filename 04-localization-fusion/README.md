<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

## M04 — Định Vị, Hợp Nhất Cảm Biến và GNSS/RTK

**Thời lượng:** 5 tuần (4 tuần đối với lộ trình tăng tốc 32 tuần)

### Mục tiêu học tập

- Thiết kế kiến trúc tách bạch hoàn toàn giữa **ước lượng cục bộ liên tục (`odom → base_link`)** và **định vị toàn cục không trôi (`map → odom`)** với quy tắc một chủ sở hữu duy nhất trên mỗi nhánh TF.
- Hiệu chuẩn tham số đo hành trình bánh xe / xích / góc lái / chân và xác định ma trận hiệp phương sai biến thiên theo trạng thái.
- Hợp nhất đúng đắn dữ liệu odometry nền tảng, IMU, LiDAR/Visual odometry và GNSS/RTK mà không mắc lỗi đếm trùng thông tin (data incest).
- Cài đặt máy trạng thái **Chính sách Chất lượng GNSS (`G0`–`G3`)**, thiết lập công thức tính **Ngân sách Trôi (Drift Budget)** và xử lý êm hiện tượng nhảy tọa độ `map → odom` sau khi có sóng trở lại.
- Thực hiện chuyển giao định vị mượt mà khi robot đi xuyên từ ngoài trời vào trong nhà và ngược lại trên bản đồ đã gắn tọa độ địa lý (geo-referenced map).

### Chủ đề chi tiết

#### 4.1 Cơ bản về định vị

- Độ chính xác toàn cục (sai số bị chặn nhưng có thể nhảy gián đoạn) đối lập với tính liên tục cục bộ (mượt mà để phục vụ vòng điều khiển phản hồi nhưng sai số trôi vô hạn theo quãng đường).
- Quy tắc bất khả xâm phạm của chuẩn REP-105: **chỉ duy nhất một node được phép phát `odom → base_link`**, và **chỉ duy nhất một node/trình quản lý được phép phát `map → odom`**.
- Định vị trên bản đồ 2D có sẵn (`AMCL`, chế độ định vị của `slam_toolbox`) so với định vị trên bản đồ đám mây điểm 3D có sẵn (NDT đa phân giải, GICP, đối sánh bản đồ con).
- Tái định vị toàn cục khi không biết vị trí ban đầu (Scan Context / Nhánh-và-Cận 3D `BBS3D` ☆), phát hiện trạng thái "robot bị bắt cóc" (kidnapped robot), và chấm điểm độ tin cậy định vị qua điểm khớp hình học / sai số đổi mới (innovation).

#### 4.2 Odometry nền tảng

- `P-DD`: Quy trình chạy hình vuông thuận-nghịch UMBmark để hiệu chuẩn tỷ lệ bán kính hai bánh và khoảng cách vết bánh xe.
- `P-SS`: Hiệu chuẩn chiều rộng cơ sở động học hiệu dụng, sự tăng góc trượt khi quay và lý do phải giảm trọng số hoặc thay hẳn vận tốc góc từ encoder xích bằng vận tốc góc con quay hồi chuyển IMU.
- `P-AK`: Hiệu chuẩn độ lệch điểm 0 góc lái và hệ số truyền cơ cấu lái Ackermann.
- `P-OM`: Hệ số trượt dọc so với trượt ngang của con lăn và nhân rộng phương sai theo độ nhẵn mặt sàn.
- `P-LG`: Đánh giá độ trôi của bộ ước lượng động học - quán tính từ hãng qua các dáng đi walk/trot và trên dốc; tự động nới rộng phương sai khi phát hiện trượt chân hoặc va đập tiếp đất mạnh.

#### 4.3 Fusion IMU và odometry

- Mô hình EKF kép kinh điển với `ekf_localization_node` / `ukf_localization_node`:
  - **EKF Cục bộ (khung `odom`):** hợp nhất vận tốc twist liên tục từ bánh/chân + vận tốc góc / gia tốc tuyến tính IMU (+ tùy chọn vận tốc twist từ LIO).
  - **EKF Toàn cục hoặc Trình quản lý Bản đồ/GNSS (khung `map`):** hợp nhất các nguồn tư thế toàn cục gián đoạn (tọa độ GNSS trong khung ENU, tư thế khớp bản đồ 3D) với odometry cục bộ và IMU.
- Cấu hình mặt nạ biến trạng thái (state masks), chế độ vi phân (`differential`) so với tương đối (`relative`), bẫy bù trừ gia tốc trọng trường, và nguyên tắc **chống đếm trùng thông tin (anti-data-incest)** (tuyệt đối không đưa tư thế đầu ra của LIO vốn đã dùng chung con IMU đó vào hợp nhất song song với chính dòng IMU thô như hai phép đo độc lập nếu không khử tương quan hoặc tách tầng vận tốc).
- Loại bỏ ngoại lai bằng ngưỡng khoảng cách Mahalanobis (`pose_rejection_threshold`, `twist_rejection_threshold`) và điều chỉnh hiệp phương sai đo lường động.

#### 4.4 Cơ bản về GNSS và RTK

- Các hệ quy chiếu trắc địa & phép chiếu: WGS84 (`lat, lon, alt`), UTM và mặt phẳng tiếp tuyến địa phương **ENU**; phân biệt độ cao elipxôit (ellipsoid height) với độ cao thủy chuẩn thực EGM96/EGM2008 (geoid/orthometric height — cực kỳ quan trọng khi ghép độ cao Z của bản đồ LiDAR 3D với độ cao GNSS).
- Phân cấp chất lượng nghiệm định vị: Không có fix (`No Fix`) → Đơn điểm (`Standalone`, ~1.5–5 m) → Vi phân `SBAS/DGPS` (~0.3–1.0 m) → **RTK Float** (~0.05–0.40 m) → **RTK Fixed** (~0.01–0.03 m phương ngang).
- Các chỉ số chất lượng bắt buộc theo dõi ngoài cờ `NavSatFix.status`: số vệ tinh nhìn thấy, hệ chòm sao, hệ số suy giảm độ chính xác hình học HDOP/PDOP, độ lệch chuẩn $\sigma$ do bộ thu tự ước lượng (bản tin NMEA `GST` / UBX `NAV-PVT`), và **tuổi dữ liệu hiệu chỉnh RTCM (`correction age`)**.
- Kiến trúc trạm tham chiếu NTRIP qua mạng di động 4G/5G hoặc radio UHF/LoRa nội bộ và thực tế rớt mạng ngoài hiện trường.
- **Bù cánh tay đòn anten (Antenna lever-arm compensation):** chiếu véc-tơ lệch tâm pha anten $p_{BA}$ qua ma trận tư thế 3D của thân xe ($R_{WB}$) để khi xe nghiêng trên dốc hoặc thân robot 4 chân lắc lư không biến thành dao động vị trí ngang hàng chục centimet tại `base_link`.
- **Xác định góc hướng toàn cục (Global heading):** So sánh GNSS hai anten (dual-antenna moving baseline — có ngay góc yaw chính xác kể cả khi đứng yên, miễn nhiễm nhiễu từ) với góc hướng suy từ véc-tơ vận tốc di chuyển (đòi hỏi xe chạy thẳng trên ngưỡng tốc độ tối thiểu, dễ lật ngược $180^\circ$ khi xe lùi nếu xử lý sai) và rủi ro nhiễu từ kế (magnetometer) gần động cơ điện/khung thép.

#### 4.5 Chính sách chất lượng GNSS

Chất lượng GNSS bắt buộc phải điều khiển trực tiếp **ma trận hiệp phương sai đo lường** lẫn **hành vi điều hướng**, tuyệt đối không chỉ ghi dòng cảnh báo ra log. Người học phải điền số cụ thể vào các ô `<TBD>` cho robot của mình, tham khảo Dải giá trị mẫu v1.2 dưới đây (minh họa cho robot ngoài trời chạy `1.0–1.5 m/s` trên lối đi rộng `1.5–2.0 m`):

| Trạng thái | Điều kiện kích hoạt (kèm Tham chiếu mẫu v1.2) | Hành vi của Bộ ước lượng / Hợp nhất | Hành vi Điều hướng & Quản lý Nhiệm vụ |
|---|---|---|---|
| **G0 — Tốt (Healthy)** | RTK Fixed **VÀ** tuổi hiệu chỉnh `< <TBD>` *(Mẫu: `2.0–3.0 s`)* **VÀ** $\sigma_{xy} < \text{<TBD>}$ *(Mẫu: `0.05 m`)* | Hợp nhất tọa độ GNSS ENU với phương sai do bộ thu báo (đặt sàn tối thiểu VD $(0.03\text{ m})^2$) | Chạy tốc độ hành trình định mức (`100%`); dung sai hành lang lộ trình tiêu chuẩn |
| **G1 — Suy giảm (Degraded)** | RTK Float **HOẶC** tuổi hiệu chỉnh thuộc `[<TBD>, <TBD>]` *(Mẫu: `3–10 s`)* **HOẶC** $\sigma_{xy} \in [\text{<TBD>}, \text{<TBD>}]$ *(Mẫu: `0.05–0.30 m`)* | Hợp nhất GNSS với phương sai bơm phồng ($\ge 4\times \sigma^2$ bộ thu); siết chặt cổng Mahalanobis chống nhiễu đa đường | Giảm tốc độ tối đa xuống `<TBD>%` *(Mẫu: `50–60%`)*; dựa chặt vào nhận thức vật cản 3D cục bộ; gửi cảnh báo nhẹ về trung tâm |
| **G2 — Kém (Poor)** | Standalone / DGPS **HOẶC** tuổi hiệu chỉnh `> <TBD>` *(Mẫu: `10–15 s`)* **HOẶC** $\sigma_{xy} > \text{<TBD>}$ *(Mẫu: `0.30 m`)* | Ngừng đưa GNSS vào `map → odom` (chỉ lưu đối chiếu thô); chạy hoàn toàn bằng LIO + odometry cục bộ | Bắt đầu đếm quãng đường **Ngân sách Trôi**; hạ tốc độ xuống `<TBD>%` *(Mẫu: `30–40%`)*; tìm tới điểm thoáng trời kế tiếp hoặc cửa bàn giao vào bản đồ trong nhà |
| **G3 — Mất sóng / Hết ngân sách** | Mất fix / bị cổng lọc loại bỏ **VÀ** quãng đường/thời gian từ lần G0/G1 cuối vượt **Ngân sách Trôi** `<TBD>` *(Mẫu: `25–60 m` tùy độ trôi LIO & bề rộng đường)* | Ngắt hoàn toàn GNSS; bật cờ lỗi chẩn đoán `LOCALIZATION_UNSAFE` | Giảm tốc dừng có kiểm soát tại vị trí an toàn cục bộ ngay tại chỗ/gần nhất; giữ trạng thái an toàn; yêu cầu người vận hành can thiệp |

**Yêu cầu chứng minh công thức Ngân sách Trôi (Drift Budget):**
Từ tốc độ trôi ngang phân vị thứ 95 đo được thực tế của hệ odometry/LIO cục bộ $r_{\text{drift}}$ (tính bằng mét lệch trên mỗi mét đi được, VD $0.01\text{ m/m} = 1\%$) và khoảng hở an toàn ngang còn lại của lối đi $M_{\text{lat}} = W_{\text{hành\_lang}}/2 - W_{\text{robot}}/2 - \sigma_{\text{ban\_đầu}}$, quãng đường tối đa robot được phép tự đi khi mất GNSS bị chặn trên bởi:

$$D_{\text{budget}} = \frac{M_{\text{lat}}}{\gamma_{\text{safety}} \cdot r_{\text{drift}}}$$

trong đó $\gamma_{\text{safety}} \ge 1.5$ là hệ số an toàn. Mọi học viên phải trình bày phép tính này từ chính số đo độ trôi thực nghiệm ở M02/M04 của mình.

**Xử lý nhảy bậc tọa độ `map → odom` khi có sóng trở lại (Jump handling):**
Khi RTK Fixed (`G0`) phục hồi sau khi robot đã đi `50 m` trong trạng thái `G2`, phép biến đổi `map → odom` có thể nhảy vọt `0.5–1.0 m`. Nếu áp ngay bước nhảy tức thời đó vào một costmap đang neo theo khung `map` hoặc bộ bám quỹ đạo, robot sẽ đánh lái giật cục cực nguy hiểm hoặc tự đâm vào bóng ma vật cản. Người học bắt buộc cài đặt và kiểm chứng chính sách xử lý nhảy:
- Bộ điều khiển cục bộ và bản đồ chi phí cục bộ (`local_costmap`) **bắt buộc** chạy trong khung liên tục `odom` (`global_frame: odom`).
- Các bước hiệu chỉnh `map → odom` lớn (`> <ngưỡng_nhảy>`, VD `0.20 m` hoặc `5°`) phải được **làm mượt thông thấp dần theo quãng đường/thời gian** hoặc chỉ áp dụng sau một **nhịp dừng ngắn có kiểm soát kèm lập kế hoạch lại đường đi toàn cục**.

#### 4.6 Kiến trúc định vị đa cảm biến

- Frame tham chiếu toàn cục (`earth`/`map`) so với frame cục bộ liên tục (`odom`).
- Phép đo dư thừa và đối chiếu chéo giữa các nguồn.
- Chọn nguồn có tính đến covariance.
- Giám sát sức khỏe định vị và chẩn đoán.

#### 4.7 Chuyển tiếp trong/ngoài nhà và geo-reference bản đồ

- Thiết lập **Gốc quy chiếu ENU của khu vực (Site ENU Datum:** `datum_lat, datum_lon, datum_alt`) neo vào các mốc tọa độ RTK ngoài trời đã khảo sát.
- Căn chỉnh bản đồ LiDAR 3D trong nhà / hiên tòa nhà khớp vào hệ tọa độ ENU của khu vực (phép biến đổi `SE(2)` + độ cao `z` thẳng đứng theo trọng trường từ ít nhất 3 đoạn quỹ đạo có RTK Fixed ngoài sân).
- Thiết kế Vùng đệm Chuyển tiếp ("buồng đệm" dưới mái hiên / cửa ra vào tòa nhà): chạy song song định vị khớp bản đồ LiDAR và GNSS, kiểm tra độ lệch nhất quán giữa hai nguồn ($\|p_{\text{map}} - p_{\text{gnss}}\| < \tau$), và bàn giao mượt quyền phát `map → odom` mà không cần dừng xe hay gây giật tư thế.

#### 4.8 Quản lý bản đồ dài hạn ☆

- Ghép bản đồ đa phiên làm việc, phát hiện thay đổi cấu trúc tạm thời so với vĩnh viễn và quản lý phiên bản bản đồ.

#### Các gói ROS 2 Tham chiếu cho Định vị & Hợp nhất Cảm biến

| Gói / Hệ thống | Vai trò | Trạng thái trên ROS 2 Jazzy / Humble & Lưu ý kỹ thuật |
|---|---|---|
| **`robot_localization`** | Lọc trạng thái EKF/UKF + `navsat_transform_node` | Có sẵn gói nhị phân `apt` trên Humble & Jazzy; công cụ tiêu chuẩn công nghiệp cho EKF cục bộ & quy đổi gốc ENU |
| **`nav2_amcl` / `slam_toolbox`** | Định vị trên bản đồ LiDAR 2D | Gói `apt` chính thức; nhẹ, ổn định cho không gian trong nhà có mặt cắt tường 2D cố định |
| **`lidarslam_ros2` / `pcl_localization_ros2`** | Định vị NDT / GICP 3D trên bản đồ điểm có sẵn | Các gói ROS 2 gọn nhẹ dùng `ndt_omp` / `fast_gicp`; lưu ý bật đúng cờ tối ưu OpenMP/NEON trên kiến trúc ARM64 (Jetson) |
| **`GLIM` (chế độ định vị / đa phiên)** | Định vị bản đồ đồ thị nhân tử 3D | Kiến trúc C++/ROS 2 hiện đại (chạy được cả CPU lẫn CUDA); tương thích sạch với Jazzy |
| **`bbs3d_ros2` ☆** | Tái định vị toàn cục LiDAR 3D không cần vị trí đoán đầu | Công cụ mở rộng dùng giải bài toán robot bị bắt cóc trong không gian 3D bằng thuật toán nhánh-và-cận |

### Bài thực hành Lab

- **LAB-04-01 [P]:** Hiệu chuẩn tham số odometry hệ thống (VD: bài test UMBmark / độ trượt quay / hệ số bước chân) và khớp hàm hiệp phương sai thực nghiệm từ sai số dư qua nhiều lượt chạy *(tích lũy vào Dự án P08)*.
- **LAB-04-02 [P]:** Cấu hình EKF cục bộ của `robot_localization` (`odom → base_link`) hợp nhất vận tốc twist nền tảng đã hiệu chuẩn + IMU; chứng minh tính trơn liên tục và chỉ số đổi mới NIS nằm trong ngưỡng $\chi^2$ *(tích lũy vào Dự án P08)*.
- **LAB-04-03:** Chạy định vị trên bản đồ có sẵn (cả `AMCL` 2D và một bộ định vị NDT/GICP 3D trên bản đồ đám mây điểm thu từ M02); đo bán kính miền hội tụ và thời gian hội tụ khi cố tình đặt sai tư thế khởi tạo ($\pm 1.5\text{ m}, \pm 25^\circ$) *(tích lũy vào Dự án P08)*.
- **LAB-04-04:** Cài đặt/cấu hình bộ quy đổi tọa độ trắc địa sang khung ENU địa phương có **bù đầy đủ cánh tay đòn anten 3D**; kiểm chứng khi nghiêng khung xe $15^\circ$ tại chỗ thì tọa độ ngang ENU ước lượng của `base_link` không bị trôi lệch *(tích lũy vào Dự án P08)*.
- **LAB-04-05:** Tích hợp LIO/odometry cục bộ + IMU + GNSS/RTK (kèm góc hướng từ anten kép hoặc véc-tơ chuyển động) thành kiến trúc định vị kép toàn cục / cục bộ hoàn chỉnh *(hoàn tất Dự án P08)*.
- **LAB-04-06:** Kiểm toán quyền sở hữu và tính liên tục của cây TF2: xác nhận không có bất kỳ xung đột hai node cùng phát một khung nào trên `/tf`, đạo hàm vận tốc trên `odom → base_link` liên tục, và `local_costmap` hoàn toàn miễn nhiễm với các nhịp cập nhật `map → odom` *(tích lũy vào Dự án P08)*.
- **LAB-04-07:** Tiêm chuỗi kịch bản suy giảm GNSS thực tế (`G0 Fixed` → gai nhiễu đa đường → `G1 Float` → `G2 Standalone` → `G3 Mất sóng hoàn toàn` → `G0 Bắt lại sóng đột ngột`); kiểm chứng chuyển trạng thái chính sách, thực thi đúng Ngân sách Trôi và xử lý nhảy tọa độ êm ái không làm rung lắc bộ điều khiển *(tích lũy vào Dự án P09)*.
- **LAB-04-08:** Viết node `LocalizationHealthMonitor` xuất bản tin `diagnostic_msgs/DiagnosticArray` cùng trạng thái sức khỏe định vị tổng hợp (`HEALTHY`, `DEGRADED`, `DRIFT_BUDGET`, `LOST`) để cây hành vi Nav2 và Trình quản lý Nhiệm vụ sử dụng *(tích lũy vào Dự án P09)*.
- **LAB-04-09:** Gắn tọa độ địa lý ENU cho bản đồ LiDAR khu vực cửa tòa nhà và chạy khép kín lộ trình Ngoài sân (RTK) ↔ Vùng đệm mái hiên ↔ Trong nhà (Bản đồ 3D/2D) khứ hồi liên tục *(hoàn tất Dự án P09)*. *(Đưa vào phần Cốt lõi ở bản v1.2 để đáp ứng trực tiếp bài nghiệm thu `CAP-007`; chuyển bản đồ đa tầng lầu giữ ở mục Mở rộng ☆).*

### Sản phẩm bàn giao

- Tài liệu Thiết kế Kiến trúc Định vị (bảng phân quyền sở hữu TF, ngân sách tần số/độ trễ cảm biến, giải trình chống đếm trùng dữ liệu và đặc tả gốc ENU).
- Dự án **P08** (Hệ thống Định vị Đa cảm biến & Hợp nhất GNSS có Bù Cánh tay đòn).
- Dự án **P09** (Chính sách Chất lượng GNSS, Ngân sách Trôi chứng minh bằng số liệu, Bộ xử lý Nhảy tọa độ & Bàn giao Trong nhà / Ngoài trời).

### Hoạt động theo Mạch xuyên suốt

- **T1:** Kiểm chứng hành vi dừng an toàn khi `LocalizationHealthMonitor` chuyển sang `LOST` hoặc cạn Ngân sách Trôi (`CAP-006`, `CAP-013`).
- **T2:** Khởi tạo bộ thu GNSS/RTK + luồng NTRIP trên máy tính nhúng (`Mode H`) hoặc Gazebo NavSat + rosbag RTK thực địa (`Mode S`).
- **T3:** Thiết lập dây chuyền chấm điểm sai số ngoài trời đối chiếu với Ground Truth.
- **T4:** Hoàn thành cột mốc đồ án **CM4**.

### Đánh giá học phần

Người học phải giải thích thấu đáo vì sao việc đẩy trực tiếp các bước nhảy tọa độ GNSS trong khung `map` vào bộ điều khiển bám quỹ đạo là cực kỳ nguy hiểm, trình bày rõ phép tính ra con số Ngân sách Trôi từ tốc độ trôi LIO/odometry đo được, và trình diễn quá trình robot đi xuyên từ ngoài sân vào trong nhà rồi quay ra không hề bị giật hay mất kiểm soát tư thế.

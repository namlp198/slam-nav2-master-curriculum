# Giáo trình SLAM & Nav2 Master Curriculum

**Phiên bản:** 1.1 (bản tiếng Việt)
**Ngày:** 2026-12-15
**Loại chương trình:** Lộ trình làm chủ Kỹ thuật Robotics
**Nền tảng mục tiêu:** Robot di động tự hành thuộc mọi lớp chuyển động: bánh vi sai, skid-steer/xích, Ackermann, omni/mecanum và robot chân
**Thời lượng tham chiếu:** 32 tuần nội dung lõi, cộng các chủ đề mở rộng tùy chọn
**Stack lõi:** Ubuntu 22.04 + ROS 2 Humble (có lộ trình chuyển sang Ubuntu 24.04 + ROS 2 Jazzy), C++17, Python 3

> Ghi chú về thuật ngữ: các thuật ngữ kỹ thuật được giữ nguyên tiếng Anh (SLAM, odometry, costmap, TF…) để khớp với tài liệu, mã nguồn và công cụ. Xem bảng thuật ngữ ở Mục 15.

---

# 0. Quản lý tài liệu

## 0.1 Nhật ký thay đổi

| Phiên bản | Ngày | Tóm tắt |
|---|---|---|
| 1.0 | — | Bản đầu tiên, tập trung vào capstone robot bốn chân. |
| 1.1 | 2026-12-15 | Chuyển sang đa nền tảng với hệ thống Platform Profile cho 5 lớp chuyển động. Bổ sung odometry theo nền tảng (bánh, xích, chân), chọn planner/controller Nav2 theo mô hình chuyển động, toán cho LIO (ESKF/IEKF, manifold, preintegration, kiểm định nhất quán), đánh giá định lượng (ATE/RPE, ground truth, dataset), custom costmap layer cho khả năng vượt địa hình, chướng ngại âm, chuyển tiếp trong/ngoài nhà, vận hành GNSS/RTK và bảng trạng thái suy giảm, track an toàn xuyên suốt, bring-up phần cứng và ngân sách tính toán từ sớm, hiệu năng ROS 2, CI và regression theo rosbag, quản lý bản đồ dài hạn, các milestone capstone, ma trận truy vết, mẫu tiêu chí nghiệm thu, kế hoạch vòng đời phần mềm, bảng thuật ngữ. Gắn nhãn lõi/mở rộng cho từng chủ đề. |

## 0.2 Cách sử dụng tài liệu

- Nội dung **lõi** là bắt buộc để hoàn thành chương trình. Nội dung **mở rộng** (đánh dấu ☆) là tùy chọn, có thể học sau phần lõi hoặc thay cho các mục lõi không áp dụng với nền tảng của người học.
- Mỗi lab, dự án và bài kiểm tra nghiệm thu phải ghi rõ **Platform Profile** (Mục 2) đã sử dụng.
- Mỗi lab phải ghi chính xác phiên bản OS, bản phân phối ROS 2, Nav2, trình mô phỏng và các gói bên thứ ba.
- Các chỗ giữ chỗ như `<TBD>` trong bảng nghiệm thu phải được thay bằng giá trị số trước khi bắt đầu kiểm thử.

## 0.3 Tiêu chí rà soát cho các bản sau

Một bản sửa đổi được chấp nhận khi giữ nguyên tính truy vết (Mục 8) đầy đủ, mọi bài đánh giá của module đều đo lường được, và đã được đối chiếu với bằng chứng hoàn thành của ít nhất một người học.

---

# 1. Tổng quan chương trình

## 1.1 Mục đích

Giáo trình này xây dựng hiểu biết sâu và thực hành về Simultaneous Localization and Mapping (SLAM), localization, sensor fusion và điều hướng tự hành bằng ROS 2 Nav2, áp dụng cho **mọi lớp robot di động**.

Lộ trình dành cho kỹ sư muốn làm được nhiều hơn việc khởi chạy các package có sẵn. Khi kết thúc, người học có thể:

- Giải thích nền tảng toán học và thuật toán của SLAM, ước lượng trạng thái và điều hướng.
- Đọc, gỡ lỗi, chỉnh sửa và tích hợp phần mềm robotics mã nguồn mở.
- Xây dựng pipeline đầy đủ gồm lập bản đồ, định vị, lập kế hoạch và điều hướng.
- Chọn thuật toán, mô hình chuyển động và bộ điều khiển phù hợp với lớp chuyển động và bộ cảm biến của robot.
- Đánh giá hiệu năng bằng thí nghiệm lặp lại được và tiêu chí bằng số.
- Vận hành trong nhà và ngoài trời, gồm điều hướng GNSS/RTK và định vị suy giảm.
- Đưa an toàn, độ tin cậy và khả năng quan sát vào hệ thống ngay từ đầu.
- Biến nguyên mẫu hoạt động được thành sản phẩm robotics có thể bảo trì.

## 1.2 Phạm vi

**Trong phạm vi**

- Robot di động mặt đất hoạt động trong môi trường 2D hoặc 2.5D: kho, nhà máy, văn phòng, khuôn viên, nông trại, công trường, đường ngoài trời.
- Các lớp chuyển động: bánh vi sai, skid-steer và xích, Ackermann (kiểu ô tô), toàn hướng (mecanum hoặc omni), và robot chân (quadruped là trường hợp tham chiếu).
- LiDAR 2D và 3D, camera (mono, stereo, RGB-D), IMU, odometry bánh/xích/chân, GNSS/RTK.

**Ngoài phạm vi** (có thể bổ sung như phần mở rộng)

- Phương tiện bay và dưới nước.
- Robot thao tác di động và lập kế hoạch cánh tay.
- Điều phối đội robot ngoài namespace đa robot cơ bản.
- Điều khiển toàn thân và thiết kế dáng đi cho robot chân (giáo trình coi bộ điều khiển locomotion là hệ con do nhà sản xuất cung cấp hoặc phát triển riêng).
- Leo cầu thang đầy đủ cho bất kỳ nền tảng nào, trừ khi nền tảng của người học hỗ trợ chính thức.

## 1.3 Điều kiện tiên quyết

| Lĩnh vực | Mức yêu cầu |
|---|---|
| Linux | Thành thạo shell, gói phần mềm, mạng, phân quyền, cơ bản về systemd |
| C++ | C++14/17: lớp, template, smart pointer, STL, CMake |
| Python | Viết script, NumPy, vẽ đồ thị |
| Toán | Đại số tuyến tính, giải tích đại học, xác suất cơ bản |
| ROS 2 | Biết trước thì tốt nhưng không bắt buộc; M00 bao phủ phần cơ bản |
| Git | Nhánh, pull request, tag |

## 1.4 Thời gian đầu tư

Kế hoạch 32 tuần giả định **15–20 giờ mỗi tuần** (khoảng 500–640 giờ). Người học bán thời gian với 8–10 giờ mỗi tuần nên dự kiến 55–65 tuần, hoặc chỉ học phần lõi. Lịch trình chỉ là tham chiếu, không phải hạn chót: hãy dành thêm thời gian cho bất kỳ chủ đề nào chưa đạt mức hiểu biết yêu cầu.

## 1.5 Triết lý học tập

Chương trình theo năm giai đoạn:

1. **Understand (Hiểu):** học toán, mô hình, giả định và thuật toán.
2. **Reproduce (Tái hiện):** chạy các bản triển khai tham chiếu và tái hiện hành vi đã công bố trên dataset công khai.
3. **Implement (Triển khai):** tự viết phiên bản đơn giản của các thuật toán và thành phần quan trọng.
4. **Integrate (Tích hợp):** kết nối cảm biến, định vị, planner, controller và giao diện chuyển động của robot.
5. **Optimize (Tối ưu):** đo hiệu năng, xác định chế độ lỗi và cải thiện độ tin cậy.

Hai nguyên tắc bổ sung áp dụng xuyên suốt:

- **Cấu hình không phải là hiểu biết.** Không dùng việc cấu hình package để thay cho hiểu hệ thống.
- **Đo, đừng nhìn bằng mắt.** Một bản đồ trông đẹp hay một robot "có vẻ" điều hướng tốt không phải là bằng chứng. Mọi nhận định phải có số đo, phương pháp và dataset đi kèm.

## 1.6 Kết quả mục tiêu

Capstone là một robot di động tự hành, thuộc lớp nền tảng do người học chọn, có thể:

- Xây dựng, lưu, quản lý phiên bản và tái sử dụng bản đồ.
- Định vị bằng các cảm biến bổ trợ nhau và báo cáo độ tin cậy định vị.
- Điều hướng trong nhà bằng ROS 2 Nav2.
- Điều hướng ngoài trời bằng GNSS/RTK và cảm nhận cục bộ.
- Chuyển tiếp giữa vận hành trong nhà và ngoài trời mà không mất tính nhất quán của tư thế.
- Tiếp tục vận hành an toàn khi chất lượng RTK giảm từ Fixed xuống Float, Differential hoặc mất fix, theo chính sách đã định nghĩa.
- Phát hiện chướng ngại dương và âm, đánh giá khả năng vượt địa hình phù hợp lớp chuyển động.
- Chuyển lệnh điều hướng thành lệnh mà giao diện điều khiển chuyển động chấp nhận, trong giới hạn động học và động lực học.
- Vào trạng thái an toàn khi có lỗi đã định nghĩa, độc lập với phần mềm điều hướng.
- Báo cáo trạng thái nhiệm vụ, tư thế, chất lượng định vị và lỗi điều hướng cho ứng dụng mission-control.

---

# 2. Hồ sơ nền tảng robot (Robot Platform Profiles)

Giáo trình không phụ thuộc nền tảng. Mỗi người học chọn một **Platform Profile chính** ngay từ đầu (và có thể thêm một profile phụ để so sánh). Các lab đánh dấu **[P]** phải hoàn thành trên profile chính của người học, trong mô phỏng hoặc trên phần cứng.

## 2.1 Các lớp chuyển động

| Profile | Lớp | Lệnh chuyển động điển hình | Ràng buộc chuyển động | Nguồn odometry chính | Chế độ lỗi điển hình |
|---|---|---|---|---|---|
| **P-DD** | Bánh vi sai | `vx, wz` | Non-holonomic; quay tại chỗ được | Encoder bánh + IMU | Trượt bánh trên sàn nhẵn, nhiễu từ bánh caster, sai hệ số encoder |
| **P-SS** | Skid-steer / xích | `vx, wz` | Non-holonomic; quay gây trượt ngang lớn; lực cản quay phụ thuộc địa hình | Encoder xích/bánh + IMU (yaw từ encoder thường kém tin cậy) | Sai số yaw lớn khi quay, trượt phụ thuộc địa hình, rung |
| **P-AK** | Ackermann (kiểu ô tô) | `v, góc lái` (hoặc `vx, wz` với bán kính tối thiểu) | Có bán kính quay tối thiểu; không quay tại chỗ; lùi có thể bị hạn chế | Encoder bánh + góc lái + IMU | Đường đi không khả thi gần chướng ngại, thao tác kiểu đỗ xe, hiệu chuẩn góc lái |
| **P-OM** | Toàn hướng (mecanum / omni) | `vx, vy, wz` | Holonomic; chuyển động ngang thường kém chính xác hơn | Encoder bánh + IMU | Trượt con lăn, nhạy với mặt sàn, trôi ngang |
| **P-LG** | Robot chân (quadruped tham chiếu) | `vx, vy, wz` (+ tư thế thân, chế độ dáng đi) qua API nhà sản xuất | Gần holonomic trong mặt phẳng; giới hạn tốc độ phụ thuộc dáng đi và địa hình; thân dao động khi bước | Odometry động học chân + ước lượng tiếp xúc + IMU (của nhà sản xuất hoặc tự xây) | Trượt chân, odometry trôi phụ thuộc dáng đi, cảm biến rung lắc, pitch/roll thân ảnh hưởng cảm nhận |

## 2.2 Phiếu mô tả Profile

Ngay từ đầu chương trình, mỗi người học viết một phiếu Platform Profile một trang gồm:

1. Lớp chuyển động và giao diện lệnh chuyển động (topic, API, đơn vị, tần số, hành vi timeout).
2. Giới hạn động học: vận tốc tối đa dọc/ngang/góc, gia tốc, bán kính quay tối thiểu, độ dốc và độ cao bậc tối đa.
3. Footprint (đa giác) và khoảng sáng gầm/thân.
4. Bộ cảm biến, vị trí lắp và trường nhìn (gồm vùng mù do thân robot).
5. Các nguồn odometry và đặc tính sai số kỳ vọng.
6. Nền tảng tính toán và ngân sách CPU/GPU/bộ nhớ/công suất.
7. Hệ thống an toàn: E-stop phần cứng, scanner hoặc bumper an toàn (nếu có), dừng bảo vệ của nhà sản xuất.
8. Môi trường vận hành: trong nhà, ngoài trời, loại địa hình, ánh sáng, thời tiết.

Phiếu này là đầu vào cho mọi quyết định phụ thuộc nền tảng trong M03–M07, và được quản lý phiên bản cùng repository của người học.

## 2.3 Các quyết định phụ thuộc nền tảng được giáo trình bao phủ

| Quyết định | Được đề cập ở |
|---|---|
| Mô hình odometry và covariance | M00, M04 |
| Lắp cảm biến, extrinsic và bù chuyển động | M02, T2 |
| Global planner và mô hình chuyển động (2D, Hybrid-A*, State Lattice) | M03 |
| Local controller và mô hình chuyển động (DiffDrive, Omni, Ackermann) | M03 |
| Footprint, inflation và khoảng hở | M03 |
| Chính sách khả năng vượt địa hình | M05 |
| Bộ chuyển lệnh chuyển động và giới hạn | M03, M05 |
| Quãng đường dừng và vùng an toàn | T1, M05 |

---

# 3. Cấu trúc chương trình

## 3.1 Các module

| Module | Chủ đề | Thời lượng | Tuần |
|---|---|---:|---|
| M00 | Toán, Robotics và ROS 2 nền tảng | 3 tuần | 1–3 |
| M01 | Toán SLAM và ước lượng trạng thái | 4 tuần | 4–7 |
| M02 | LiDAR, Visual và LiDAR-Inertial SLAM | 5 tuần | 8–12 |
| M03 | Kiến trúc ROS 2 Nav2 và thích ứng nền tảng | 5 tuần | 13–17 |
| M04 | Định vị, Sensor Fusion và GNSS/RTK | 4 tuần | 18–21 |
| M05 | Điều hướng nâng cao: địa hình, ngoài trời và nhiệm vụ | 4 tuần | 22–25 |
| M06 | Tích hợp hệ thống, hiệu năng và độ tin cậy | 4 tuần | 26–29 |
| M07 | Phát triển sản phẩm robot tự hành | 3 tuần | 30–32 |
| **Tổng** | | **32 tuần** | |

## 3.2 Các track xuyên suốt

Các track chạy song song với module thay vì đặt sau cùng. Mỗi module liệt kê các hoạt động của track đến hạn trong những tuần của nó.

| Track | Chủ đề | Chạy trong |
|---|---|---|
| **T1** | Kỹ thuật an toàn | Tuần 1–32 |
| **T2** | Bring-up phần cứng và ngân sách tính toán | Tuần 4–29 |
| **T3** | Đánh giá, dataset và ground truth | Tuần 8–32 |
| **T4** | Các milestone capstone | Tuần 1–32 |

## 3.3 Lộ trình tổng quan

```text
M00 Nền tảng ──► M01 Ước lượng ──► M02 SLAM ──► M03 Nav2 ──► M04 Định vị ──► M05 Điều hướng nâng cao ──► M06 Tích hợp ──► M07 Sản phẩm
   │                                  │            │             │                 │                          │                │
   └── T1 An toàn (sổ mối nguy dày lên sau mỗi module) ───────────────────────────────────────────────────────────────────────┘
                                      └── T2 Phần cứng & ngân sách tính toán ─────────────────────────────────────┘
                                      └── T3 Đánh giá & dataset ──────────────────────────────────────────────────────────────┘
   └── T4 Milestone capstone CM0 ... CM8 ────────────────────────────────────────────────────────────────────────────────────────┘
```

---

# 4. Chương trình chi tiết

## M00 — Toán, Robotics và ROS 2 nền tảng

**Thời lượng:** 3 tuần

### Mục tiêu học tập

- Làm việc tự tin với vector, ma trận, phép quay và biến đổi đồng nhất.
- Hiểu hệ tọa độ, quy ước frame và biến đổi vật rắn.
- Mô hình hóa chuyển động của lớp robot của mình và hiểu sai số odometry.
- Dùng công cụ ROS 2 để kiểm tra dữ liệu cảm biến, timestamp và hệ tọa độ.

### Chủ đề

#### 0.1 Đại số tuyến tính

- Vector, ma trận, nhân ma trận, chuyển vị, nghịch đảo, định thức, hạng.
- Trị riêng và vector riêng; ma trận xác định dương (bán xác định).
- Tính trực giao và ma trận quay.
- Bài toán bình phương tối thiểu và phương trình chuẩn.
- Phân rã QR, Cholesky và Singular Value Decomposition (SVD).
- Ma trận thưa (giới thiệu cho M01).

#### 0.2 Hình học 3D và nhóm Lie (giới thiệu)

- Tọa độ Descartes và tọa độ đồng nhất.
- Ma trận quay, góc Euler (và gimbal lock), trục-góc và quaternion.
- SO(2), SE(2), SO(3) và SE(3).
- Ánh xạ mũ và logarit; không gian tiếp tuyến và nhiễu nhỏ (đào sâu ở M01).
- Hợp thành và nghịch đảo frame; biến đổi điểm giữa các frame cảm biến, robot và thế giới.

#### 0.3 Xác suất và ước lượng

- Biến ngẫu nhiên, phân phối xác suất, phân phối Gauss và covariance.
- Quy tắc Bayes và xác suất có điều kiện.
- Nhiễu đo lường và nhiễu quá trình.
- Ước lượng hợp lý cực đại (ML) và hậu nghiệm cực đại (MAP).
- Lan truyền bất định qua hàm tuyến tính và phi tuyến.

#### 0.4 Mô hình chuyển động robot

- Động học bánh vi sai.
- Động học skid-steer và sự dịch chuyển tâm quay tức thời do trượt.
- Mô hình Ackermann (bicycle) và bán kính quay tối thiểu.
- Động học mecanum và bánh omni.
- Robot chân xem như đế holonomic phẳng: lệnh vận tốc thân, chế độ dáng đi và vai trò của bộ điều khiển locomotion.
- Odometry và dead reckoning; sai số hệ thống và sai số ngẫu nhiên.
- Mô hình covariance của odometry cho từng lớp.

#### 0.5 Quy ước frame

- REP-103 (đơn vị và quy ước tọa độ) và REP-105 (các frame `earth`, `map`, `odom`, `base_link`).
- REP-145 (quy ước cảm biến IMU).
- ENU và NED.

#### 0.6 Nền tảng ROS 2

- Node, topic, service, action và parameter.
- Profile QoS và các lỗi lệch QoS phổ biến.
- Thời gian: thời gian hệ thống, thời gian ROS, thời gian mô phỏng.
- TF2 và cây biến đổi; biến đổi tĩnh và động.
- `sensor_msgs`, `geometry_msgs`, `nav_msgs`.
- `rosbag2`, RViz2 và công cụ dòng lệnh.
- URDF/xacro và `robot_state_publisher`.

### Lab thực hành

- **LAB-00-01:** Cài đặt các phép biến đổi tọa độ 2D và 3D (C++ với Eigen) kèm unit test.
- **LAB-00-02:** Chuyển đổi giữa góc Euler, quaternion và ma trận quay; minh họa gimbal lock.
- **LAB-00-03 [P]:** Cài đặt bộ tích phân dead-reckoning cho Platform Profile của bạn và so sánh với một lớp khác (ví dụ vi sai so với Ackermann).
- **LAB-00-04 [P]:** Viết URDF/xacro của robot với đầy đủ frame cảm biến; xây dựng và trực quan hóa cây TF.
- **LAB-00-05:** Ghi và phát lại các topic IMU, odometry và point cloud.
- **LAB-00-06:** Kiểm tra timestamp, frame ID, QoS và tần số message; phát hiện lỗi lệch QoS và lệch timestamp được cố ý chèn vào.

### Sản phẩm bàn giao

- Phiếu Platform Profile (Mục 2.2), phiên bản 1.
- Tài liệu tham chiếu hệ tọa độ của robot.
- Một package ROS 2 phát và hiển thị mô hình robot.
- Một dataset cảm biến đã ghi kèm báo cáo phân tích ngắn (tần số, độ trễ, frame ID).

### Hoạt động track

- **T1:** Bắt đầu sổ mối nguy với các mối nguy cơ bản của robot (va chạm, rơi, kẹp, pin).
- **T4:** Milestone capstone CM0.

### Đánh giá

Người học phải tính được, bằng tay và bằng mã, biến đổi từ frame cảm biến bất kỳ sang frame base, và giải thích các nguồn sai số odometry chính của lớp robot mình.

---

## M01 — Toán SLAM và ước lượng trạng thái

**Thời lượng:** 4 tuần

### Mục tiêu học tập

- Hiểu bài toán SLAM và vì sao nó khó.
- Hiểu các phương pháp lọc và làm mượt cùng các giả định của chúng.
- Ước lượng đúng trên manifold (SO(3), SE(3)).
- Hiểu toán nền của các hệ LiDAR-inertial và visual-inertial hiện đại.
- Kiểm tra bộ ước lượng có nhất quán thống kê hay không.

### Chủ đề

#### 1.1 Phát biểu bài toán SLAM

- Tư thế robot và bản đồ là các biến chưa biết.
- Mô hình chuyển động và mô hình quan sát.
- SLAM trực tuyến so với full SLAM.
- Lọc so với làm mượt.
- Khả quan sát, các hướng không quan sát được và sự tăng bất định.
- Liên kết dữ liệu (data association).

#### 1.2 Lọc Bayes

- Bộ lọc Bayes: dự đoán và hiệu chỉnh.
- Kalman filter và Extended Kalman Filter (EKF).
- **Error-State Kalman Filter (ESKF)** và lý do nó được ưa chuộng cho hệ dùng IMU.
- **Iterated EKF (IEKF)** như trong họ FAST-LIO.
- Unscented Kalman Filter (UKF).
- Particle filter và Monte Carlo Localization (MCL/AMCL).
- Gating: khoảng cách Mahalanobis và kiểm định chi-bình-phương.

#### 1.3 Ước lượng trên manifold

- Nhóm Lie và đại số Lie cho SO(3) và SE(3).
- Nhiễu trái và phải cùng các Jacobian.
- Retraction và hình thức "boxplus/boxminus".
- Biểu diễn covariance trên manifold.

#### 1.4 Factor graph và bình phương tối thiểu phi tuyến

- Biểu diễn factor graph.
- Gauss-Newton và Levenberg-Marquardt.
- Tính thưa, ma trận thông tin và thứ tự biến.
- Làm mượt tăng dần (khái niệm iSAM2).
- Marginalization và bộ ước lượng cửa sổ trượt.
- Hàm mất mát robust (Huber, Cauchy) và loại ngoại lai.

#### 1.5 Mô hình IMU và preintegration

- Mô hình con quay và gia tốc kế, bias và mật độ nhiễu.
- Allan variance (khái niệm).
- IMU preintegration giữa các keyframe.

#### 1.6 SLAM dựa trên đồ thị

- Pose graph: nút, ràng buộc tư thế tương đối, loop closure.
- Tối ưu đồ thị và chế độ lỗi (loop closure sai).
- Ràng buộc chuyển đổi được (switchable constraints) và back end robust (khái niệm).

#### 1.7 Scan matching

- ICP point-to-point, point-to-plane và Generalized ICP.
- Normal Distributions Transform (NDT).
- Correlative scan matching (dùng trong SLAM 2D).
- Tìm tương ứng bằng KD-tree và voxel hashing.
- Hội tụ, cực tiểu cục bộ và suy biến hình học (hành lang, đồng trống, đường hầm).

#### 1.8 Biểu diễn bản đồ

- Occupancy grid và cập nhật log-odds.
- Voxel grid, point cloud, bản đồ đặc trưng.
- Bản đồ độ cao 2.5D.
- OctoMap và các biểu diễn thể tích; TSDF/ESDF (khái niệm).

#### 1.9 Tính nhất quán của bộ ước lượng

- NEES (normalized estimation error squared) và NIS (normalized innovation squared).
- Covariance quá tự tin so với thiếu tự tin và hậu quả với fusion và gating.

### Lab thực hành

- **LAB-01-01:** Cài đặt cập nhật occupancy grid 2D bằng log-odds.
- **LAB-01-02:** Cài đặt bộ lọc Bayes 1D/2D và particle filter.
- **LAB-01-03:** Cài đặt EKF và ESKF cho fusion IMU + vị trí trên dữ liệu tổng hợp; so sánh bằng NEES/NIS.
- **LAB-01-04:** Cài đặt ICP point-to-point và point-to-plane; đo sai số căn chỉnh và chỉ ra một trường hợp suy biến.
- **LAB-01-05:** Xây dựng và tối ưu pose graph 2D (Ceres hoặc GTSAM); chèn một loop closure sai và cho thấy tác dụng của hàm mất mát robust.
- **LAB-01-06:** So sánh độ trôi chỉ dùng odometry với kết quả đã hiệu chỉnh bằng loop closure, dùng ATE.
- **LAB-01-07 ☆:** Cài đặt IMU preintegration và kiểm chứng với tích phân trực tiếp.

### Sản phẩm bàn giao

- Báo cáo kỹ thuật giải thích kiến trúc SLAM được chọn và các giả định của nó.
- Một bản cài đặt scan matching nhỏ kèm test.
- Hình ảnh hóa tối ưu pose graph trước và sau loop closure, kèm thí nghiệm closure sai.
- Phân tích nhất quán (đồ thị NEES/NIS) của một bộ lọc.

### Hoạt động track

- **T4:** Milestone capstone CM1.

### Đánh giá

Người học phải giải thích vì sao hệ SLAM có thể tạo bản đồ trông hợp lý nhưng vẫn có sai số định vị hoặc nhất quán bản đồ đáng kể, và cho thấy NEES/NIS sẽ lộ ra một bộ ước lượng quá tự tin như thế nào.

---

## M02 — LiDAR, Visual và LiDAR-Inertial SLAM

**Thời lượng:** 5 tuần

### Mục tiêu học tập

- Hiểu mô hình đo của LiDAR, camera và IMU.
- Hiểu các hướng tiếp cận chính của SLAM LiDAR, visual và LiDAR-inertial.
- Bring-up cảm biến thật từ sớm và tích hợp vào pipeline ROS 2.
- Tính đến ảnh hưởng của thân robot và chuyển động lên dữ liệu cảm biến.
- Đánh giá chất lượng bản đồ và odometry bằng chỉ số chuẩn trên dataset công khai và dataset riêng.

### Chủ đề

#### 2.1 Cơ bản về LiDAR

- Đo thời gian bay; kiểu quét cơ khí, trạng thái rắn và không lặp lại.
- Tầm, độ phân giải góc, trường nhìn, tốc độ quét, tầm tối thiểu và vùng mù.
- LiDAR 2D so với 3D.
- Cấu trúc point cloud, timestamp từng điểm và metadata.
- Méo do chuyển động và deskewing.
- Hiệu chuẩn extrinsic và hiệu chuẩn thời gian.
- Ảnh hưởng của mưa, bụi, sương mù, kính, bề mặt đen và thực vật.

#### 2.2 Ảnh hưởng của nền tảng lên cảm biến

- Lắp cảm biến: chiều cao, độ nghiêng, trường nhìn bị thân robot che, đi dây, cách ly rung.
- Chuyển động thân: pitch và roll khi tăng/giảm tốc (bánh), rung xích (xích), dao động theo dáng đi (robot chân).
- Extrinsic tĩnh so với động (ví dụ tư thế thân robot chân, hệ treo).
- Tự lọc: loại bỏ các điểm chạm vào chính robot.

#### 2.3 Visual SLAM

- Mô hình camera pinhole và fisheye; hiệu chuẩn intrinsic và extrinsic.
- Phát hiện, mô tả và ghép đặc trưng; loại ngoại lai bằng RANSAC.
- Visual odometry: phương pháp dựa đặc trưng so với trực tiếp.
- Mơ hồ tỉ lệ của camera đơn; độ sâu stereo và RGB-D.
- Visual-inertial odometry (khái niệm).
- Giới hạn của cảm biến stereo/RGB-D chủ động ngoài trời (ánh nắng, tầm).

#### 2.4 LiDAR SLAM

- Đăng ký scan-to-scan và scan-to-map.
- LiDAR odometry dựa đặc trưng (cạnh/mặt phẳng) so với đăng ký điểm trực tiếp.
- Loop closure, nhận dạng địa điểm (ví dụ Scan Context) và tối ưu toàn cục.
- Lập bản đồ trong môi trường có cấu trúc và không có cấu trúc.

#### 2.5 LiDAR-inertial odometry (LIO)

- LIO ghép chặt so với ghép lỏng.
- IMU preintegration và deskewing dựa IMU.
- Lọc trạng thái sai số lặp (họ FAST-LIO2) so với làm mượt factor graph (họ LIO-SAM).
- Hiệu chuẩn extrinsic và thời gian LiDAR-IMU.
- Đồng bộ thời gian (đồng bộ phần cứng, PTP, gán timestamp phần mềm).
- Chuyển động suy biến và hình học suy biến; phát hiện bằng ma trận Hessian/thông tin.

#### 2.6 Phương pháp đánh giá (cùng T3)

- Absolute Trajectory Error (ATE) và Relative Pose Error (RPE).
- Căn chỉnh quỹ đạo (SE(3), Sim(3)) và các bẫy.
- Chất lượng bản đồ: khoảng cách cloud-to-cloud, độ dày tường, nhất quán loop closure.
- Chỉ số thời gian chạy: độ trễ, CPU/GPU, bộ nhớ.
- Công cụ: `evo`.

#### 2.7 Các hệ thống tham chiếu cần nghiên cứu

| Hệ thống | Loại | Ghi chú tình trạng |
|---|---|---|
| SLAM Toolbox | SLAM đồ thị LiDAR 2D | Lõi; ROS 2 native |
| Cartographer | SLAM đồ thị LiDAR 2D/3D | Mở rộng ☆; kiểm tra tình trạng bảo trì |
| RTAB-Map | SLAM đồ thị RGB-D/stereo/LiDAR | Mở rộng ☆ |
| FAST-LIO2 | LIO ghép chặt (IEKF) | Lõi; dùng bản port ROS 2, xác minh nhánh |
| LIO-SAM | LIO factor graph (GTSAM) | Lõi để nghiên cứu; nhánh ROS 2, xác minh |
| KISS-ICP | LiDAR odometry thuần LiDAR | Lõi làm baseline đơn giản |
| ORB-SLAM3 | Visual / visual-inertial | Mở rộng ☆; wrapper ROS 2 do cộng đồng duy trì |
| Point-LIO, DLIO, GLIM, FAST-LIVO2 | Biến thể LIO / LIVO hiện đại | Mở rộng ☆ |

Nghiên cứu kiến trúc, đầu vào, đầu ra, giả định, phụ thuộc và chế độ lỗi của từng hệ thống. Đừng giả định mọi package đều phù hợp với mọi cảm biến hay bản phân phối ROS 2; ghi lại chính xác repository, nhánh và commit đã dùng.

### Lab thực hành

- **LAB-02-01:** Kiểm tra và trực quan hóa point cloud LiDAR 3D, gồm timestamp từng điểm.
- **LAB-02-02:** Hiệu chuẩn camera và kiểm chứng sai số tái chiếu.
- **LAB-02-03:** Chạy SLAM Toolbox trên dataset 2D và lưu bản đồ.
- **LAB-02-04:** Chạy FAST-LIO2 và KISS-ICP trên dataset công khai có ground truth (ví dụ một chuỗi trong Newer College, Hilti SLAM Challenge hoặc dataset khác có loại cảm biến của bạn); tính ATE/RPE bằng `evo`.
- **LAB-02-05 [P]:** Bring-up driver LiDAR và IMU của riêng bạn (T2), hiệu chuẩn extrinsic LiDAR-IMU và kiểm tra đồng bộ thời gian.
- **LAB-02-06 [P]:** Ghi dataset trên robot của bạn; chạy ít nhất hai thuật toán và so sánh bằng chỉ số lặp lại được.
- **LAB-02-07 [P]:** Kiểm tra lập bản đồ với nhiễu loạn đặc thù nền tảng: phanh và quay gấp (bánh), quay tại chỗ (skid-steer), đổi dáng đi (robot chân), bị che một phần và tự chạm.
- **LAB-02-08 ☆:** Phát hiện suy biến hình học trong hành lang hoặc đồng trống từ Hessian của bài toán tối ưu.

### Sản phẩm bàn giao

- Báo cáo hiệu chuẩn cảm biến (intrinsic, extrinsic, lệch thời gian, phương pháp và phần dư).
- Cấu hình launch SLAM tái lập được, ghim phiên bản.
- Báo cáo so sánh odometry và lập bản đồ với ATE/RPE và số liệu thời gian chạy.
- Cấu hình TF cảm biến-sang-base có tài liệu, kèm lý do lắp đặt và vùng mù.

### Hoạt động track

- **T2:** Driver cảm biến chạy trên máy tính đích; đo CPU/GPU/bộ nhớ lần đầu.
- **T3:** Bắt đầu danh mục dataset; chọn phương pháp ground truth.
- **T4:** Milestone capstone CM2.

### Đánh giá

Người học phải chẩn đoán được việc lập bản đồ kém chủ yếu do cấu hình cảm biến, vị trí lắp, hiệu chuẩn, thời gian, méo chuyển động, rung nền tảng, suy biến môi trường hay tham số thuật toán, và chứng minh chẩn đoán bằng dữ liệu.

---

## M03 — Kiến trúc ROS 2 Nav2 và thích ứng nền tảng

**Thời lượng:** 5 tuần

### Mục tiêu học tập

- Hiểu kiến trúc Nav2 đầy đủ.
- Cấu hình và gỡ lỗi stack điều hướng.
- Chọn global planner, local controller và mô hình chuyển động phù hợp lớp chuyển động của robot.
- Hiểu costmap, behavior tree và hành vi phục hồi.
- Tích hợp giao diện lệnh riêng của robot mà không nhầm lẫn điều hướng với điều khiển chuyển động mức thấp.

### Chủ đề

#### 3.1 Kiến trúc Nav2

- Kiến trúc server: BT Navigator, Planner, Controller, Smoother, Behavior, Waypoint Follower, Velocity Smoother, Collision Monitor, Docking (nếu bản phân phối có).
- Lifecycle node và managed bringup.
- Map Server và vòng đời map/costmap.
- Bringup, ghép launch và composable node.
- Khác biệt giữa các bản phân phối ROS 2 (xem migration guide của bản bạn dùng).

#### 3.2 Costmap

- Lớp static, obstacle, voxel và inflation.
- Costmap filter: keepout, speed, binary.
- Footprint đa giác so với bán kính robot; footprint động.
- Nguồn quan sát, marking và clearing, tầm raytracing.
- Costmap cuộn (cục bộ) và toàn cục; tần số cập nhật và xuất bản.
- Viết plugin custom costmap layer.

#### 3.3 Lập kế hoạch toàn cục

- Dijkstra và A*; NavFn.
- Smac Planner 2D, Hybrid-A* (Dubins và Reeds-Shepp) và State Lattice.
- Theta* (đường đi mọi góc).
- Khả thi động học và bán kính quay tối thiểu.
- Làm mượt đường đi (Smoother Server).

#### 3.4 Điều khiển cục bộ

- DWB: sinh quỹ đạo, critic và cấu hình holonomic.
- Regulated Pure Pursuit (RPP).
- MPPI Controller và các mô hình chuyển động (DiffDrive, Omni, Ackermann).
- Rotation Shim controller.
- Giới hạn vận tốc và gia tốc; Velocity Smoother.
- Goal checker và progress checker.
- Dao động, sai số bám đường và phục hồi.

#### 3.5 Ghép Nav2 với nền tảng

| Profile | Global planner khuyến nghị (điểm xuất phát) | Controller khuyến nghị (điểm xuất phát) | Ghi chú |
|---|---|---|---|
| P-DD | NavFn hoặc Smac 2D; Smac Hybrid-A* khi độ cong quan trọng | RPP hoặc MPPI (DiffDrive); DWB | Cho phép quay tại chỗ |
| P-SS | Smac 2D hoặc Hybrid-A* có phạt khi quay | MPPI (DiffDrive) hoặc RPP với tốc độ quay thấp | Hạn chế quay tại chỗ; tính đến trượt trong odometry và progress check |
| P-AK | Smac Hybrid-A* hoặc State Lattice với bán kính tối thiểu thật | MPPI (Ackermann) hoặc RPP có kiểm tra bán kính | Không dùng planner giả định quay tại chỗ |
| P-OM | Smac 2D hoặc State Lattice (omni) | MPPI (Omni) hoặc DWB (holonomic) | Cân nhắc trọng số chuyển động ngang theo độ chính xác của nó |
| P-LG | Smac 2D hoặc State Lattice (omni); costmap nhận biết địa hình | MPPI (Omni) hoặc DWB (holonomic), giới hạn theo dáng đi | Đưa chi phí địa hình từ M05; tốc độ ngang thường thấp hơn tốc độ tiến |

Đây là điểm xuất phát, không phải đáp án. LAB-03-05 yêu cầu người học biện minh lựa chọn cuối cùng bằng số đo.

#### 3.6 Behavior tree

- Khái niệm behavior tree: node điều kiện, hành động, điều khiển và decorator.
- Mẫu sequence, fallback, recovery và pipeline.
- Điều phối tác vụ điều hướng; hủy goal và preemption.
- Node BT tùy chỉnh; công cụ giám sát BT (ví dụ Groot).

#### 3.7 Bộ chuyển lệnh chuyển động (Motion Command Adapter)

Nav2 là framework điều hướng, không phải bộ điều khiển chuyển động. Đầu ra của nó phải được chuyển thành lệnh mà hệ điều khiển chuyển động của robot có thể thực thi an toàn.

```text
Nav2 Planner / Controller
          |
          v
   cmd_vel (Twist / TwistStamped)
          |
          v
  Velocity Smoother / Collision Monitor
          |
          v
  Motion Command Adapter
          |
          v
 Giao diện chuyển động của robot
 (driver động cơ | ECU xe | API locomotion robot chân)
          |
          v
 Bộ điều khiển mức thấp (bánh/xích/lái/dáng đi)
          |
          v
        Robot
```

Adapter phải xử lý:

- Giới hạn lệnh, đơn vị và quy ước tọa độ.
- Chuyển sang dạng lệnh gốc (ví dụ `vx, wz` → góc lái cho Ackermann; `vx, vy, wz` → lệnh dáng đi cho robot chân).
- Co giãn tốc độ, vùng chết và tốc độ hiệu dụng tối thiểu.
- Hành vi dừng và timeout lệnh (watchdog).
- Quản lý chế độ (ví dụ chế độ dáng đi hoặc lái, bật động cơ, ghi đè thủ công).
- Phản hồi trạng thái chuyển động thực và lỗi.

#### 3.8 An toàn và phục hồi trong Nav2

- Collision Monitor: vùng dừng, giảm tốc và tiếp cận; đa giác so với hình tròn; nguồn dữ liệu.
- Giới hạn tốc độ và vùng speed filter.
- Tích hợp dừng khẩn cấp (phía phần mềm; phía phần cứng ở T1).
- Hành vi phục hồi: xóa costmap, quay, lùi, chờ (và cái nào không an toàn hoặc không thực hiện được với nền tảng, ví dụ quay tại chỗ với Ackermann).
- Phát hiện kẹt, xử lý goal thất bại, dừng an toàn và khởi động lại có kiểm soát.

### Lab thực hành

- **LAB-03-01:** Khởi chạy Nav2 trong mô phỏng với robot tham chiếu.
- **LAB-03-02 [P]:** Mô phỏng Platform Profile của bạn (URDF, plugin chuyển động, cảm biến) và chạy Nav2 trên đó.
- **LAB-03-03:** Cấu hình bản đồ tĩnh và định vị AMCL.
- **LAB-03-04 [P]:** Tinh chỉnh costmap toàn cục và cục bộ, footprint và inflation cho robot của bạn.
- **LAB-03-05 [P]:** So sánh ít nhất hai planner và hai controller cho profile của bạn trên một bộ kịch bản cố định; báo cáo tỉ lệ thành công, thời gian, độ dài đường đi, sai số bám và khoảng cách tối thiểu tới chướng ngại.
- **LAB-03-06:** Kiểm tra và tùy biến một behavior tree; thêm chuỗi phục hồi phù hợp nền tảng.
- **LAB-03-07:** Tích hợp Collision Monitor và đường dừng khẩn cấp phần mềm; đo độ trễ phản ứng.
- **LAB-03-08:** Tạo node BT tùy chỉnh hoặc hành vi Nav2 tùy chỉnh.
- **LAB-03-09 [P]:** Cài đặt Motion Command Adapter cho profile của bạn kèm timeout và giới hạn, và kiểm thử trên phần cứng hoặc thiết lập hardware-in-the-loop.

### Sản phẩm bàn giao

- Mô phỏng Nav2 hoạt động của nền tảng người học.
- Bộ tham số Nav2 có tài liệu, kèm lý do cho mỗi giá trị khác mặc định.
- Báo cáo so sánh planner/controller.
- Quy trình behavior tree tùy chỉnh.
- Thiết kế và cài đặt Motion Command Adapter.

### Hoạt động track

- **T1:** Định nghĩa vùng dừng, giảm tốc và tiếp cận từ quãng đường dừng đã đo.
- **T2:** Đo tải CPU của Nav2 trên máy tính đích.
- **T4:** Milestone capstone CM3.

### Đánh giá

Người học phải lần theo một goal điều hướng đi qua Nav2, xác định server chịu trách nhiệm từng giai đoạn, chẩn đoán lỗi bằng log, topic, TF, costmap và trạng thái behavior tree, và biện minh lựa chọn planner/controller cho nền tảng của mình bằng dữ liệu.

---

## M04 — Định vị, Sensor Fusion và GNSS/RTK

**Thời lượng:** 4 tuần

### Mục tiêu học tập

- Hiểu định vị độc lập với lập bản đồ.
- Hợp nhất odometry nền tảng, IMU, LiDAR/visual odometry và GNSS đúng cách.
- Thiết kế cây TF nhất quán với quyền sở hữu rõ ràng.
- Vận hành xuyên môi trường trong nhà và ngoài trời.
- Phát hiện và ứng phó với định vị suy giảm.

### Chủ đề

#### 4.1 Cơ bản về định vị

- Định vị toàn cục so với cục bộ.
- `map → odom → base_link`: bộ ước lượng nào sở hữu biến đổi nào và vì sao.
- AMCL; định vị bằng scan matching; định vị LiDAR 3D theo bản đồ point cloud có sẵn (NDT, GICP).
- Relocalization, nhận dạng địa điểm và bài toán kidnapped-robot.
- Chỉ số tin cậy định vị và phát hiện lỗi.

#### 4.2 Odometry nền tảng

- Odometry bánh: hiệu chuẩn bán kính bánh và khoảng cách bánh (kiểu thử nghiệm UMBmark).
- Odometry skid-steer và xích: bề rộng vệt hiệu dụng, mô hình trượt, vì sao yaw từ encoder thường được thay bằng yaw từ IMU.
- Odometry Ackermann: hiệu chuẩn góc lái.
- Odometry omni/mecanum: trượt con lăn và sai số ngang.
- Odometry chân: động học chân, phát hiện tiếp xúc, trượt chân, phụ thuộc dáng đi; dùng ước lượng trạng thái của nhà sản xuất.
- Gán covariance thực tế, có thể phụ thuộc trạng thái.

#### 4.3 Fusion IMU và odometry

- Bias, trôi của IMU và ước lượng hướng.
- Fusion EKF và UKF với `robot_localization`.
- Chế độ đo tuyệt đối, vi phân và tương đối.
- Cấu hình covariance và ảnh hưởng của nó.
- Tần số cảm biến, độ trễ và nhất quán timestamp.
- Loại ngoại lai bằng ngưỡng Mahalanobis.

#### 4.4 Cơ bản về GNSS và RTK

- Hệ tọa độ GNSS: WGS84, UTM, ENU cục bộ; độ cao geoid so với ellipsoid.
- Loại fix: không fix, standalone (đơn), DGPS/SBAS, RTK Float, RTK Fixed.
- Chỉ số chất lượng: loại fix, số vệ tinh, HDOP/PDOP, độ lệch chuẩn báo cáo, tuổi dữ liệu hiệu chỉnh.
- Nguồn hiệu chỉnh: trạm base, NTRIP/RTCM, RTK mạng; mất đường truyền (di động, radio).
- Cánh tay đòn anten; chuyển động anten trên nền tảng rung hoặc dao động.
- Heading: GNSS hai anten so với IMU/từ kế so với heading suy từ chuyển động.
- Đa đường và mất tín hiệu gần tòa nhà, cây cối và dưới mái che.
- `navsat_transform_node` và các lựa chọn thay thế.

#### 4.5 Chính sách chất lượng GNSS

Chất lượng GNSS phải được chuyển thành covariance đo và chính sách điều hướng, không chỉ ghi log. Mỗi người học phải định nghĩa một bảng như dưới đây với ngưỡng của riêng mình:

| Trạng thái | Điều kiện vào (ví dụ) | Hành vi fusion | Hành vi điều hướng |
|---|---|---|---|
| G0 Tốt | RTK Fixed, tuổi hiệu chỉnh < `<TBD>` s, σ báo cáo < `<TBD>` m | GNSS được hợp nhất với covariance chặt | Tốc độ và dung sai tuyến bình thường |
| G1 Suy giảm | RTK Float hoặc σ giữa `<TBD>` và `<TBD>` m | GNSS hợp nhất với covariance phình to; gating nghiêm hơn | Giảm tốc; dung sai hành lang tuyến mở rộng hoặc thu hẹp theo chính sách |
| G2 Kém | DGPS/standalone hoặc tuổi hiệu chỉnh > `<TBD>` s | GNSS chỉ dùng để kiểm tra thô hoặc không hợp nhất | Tiếp tục bằng odometry cục bộ trong ngân sách trôi, hoặc dừng ở điểm an toàn kế tiếp |
| G3 Mất | Không fix hoặc GNSS bị gating loại > `<TBD>` s | GNSS không hợp nhất | Dừng khi vượt ngân sách trôi; yêu cầu người vận hành |

**Ngân sách trôi (drift budget):** quãng đường hoặc thời gian tối đa robot được phép đi chỉ bằng ước lượng cục bộ, suy ra từ độ trôi odometry cục bộ đã đo (ví dụ trôi trên 100 m) và dung sai ngang của tuyến. Ghi cách suy ra trong tài liệu thiết kế định vị.

**Xử lý nhảy:** khi GNSS trở lại sau lúc mất, `map → odom` có thể nhảy. Định nghĩa cú nhảy được áp dụng ngay, làm mượt, hay chỉ áp dụng khi đứng yên, và planner cùng controller phản ứng ra sao.

#### 4.6 Kiến trúc định vị đa cảm biến

- Frame tham chiếu toàn cục (`earth`/`map`) so với frame cục bộ liên tục (`odom`).
- Phép đo dư thừa và đối chiếu chéo giữa các nguồn.
- Chọn nguồn có tính đến covariance.
- Giám sát sức khỏe định vị và chẩn đoán.

#### 4.7 Chuyển tiếp trong/ngoài nhà và geo-reference bản đồ

- Geo-reference bản đồ LiDAR: datum, điểm neo, gốc bản đồ trong ENU.
- Chuyển giao giữa định vị dựa GNSS và dựa bản đồ tại lối vào tòa nhà.
- Kiểm tra nhất quán giữa hai ước lượng trước khi chuyển.
- Nhiều bản đồ (theo tòa nhà/tầng) và chuyển đổi giữa chúng.

#### 4.8 Quản lý bản đồ dài hạn ☆

- Lập bản đồ nhiều phiên và hợp nhất bản đồ.
- Phát hiện và cập nhật thay đổi của môi trường.
- Quản lý phiên bản và metadata bản đồ.

### Lab thực hành

- **LAB-04-01 [P]:** Hiệu chuẩn odometry robot của bạn và ước lượng covariance từ số đo.
- **LAB-04-02 [P]:** Cấu hình `robot_localization` với IMU và odometry nền tảng; so sánh có và không có IMU.
- **LAB-04-03:** Chạy định vị LiDAR theo bản đồ có sẵn (AMCL 2D và một phương pháp NDT/GICP 3D); đo sự hội tụ từ tư thế khởi đầu sai.
- **LAB-04-04:** Chuyển phép đo GNSS sang frame ENU cục bộ; xử lý cánh tay đòn anten.
- **LAB-04-05:** Hợp nhất GNSS với IMU và odometry cục bộ (LIO hoặc nền tảng).
- **LAB-04-06:** Kiểm chứng quyền sở hữu và tính liên tục của `map → odom` và `odom → base_link`.
- **LAB-04-07:** Mô phỏng mất GNSS, chuyển Fixed → Float → standalone và mất hiệu chỉnh; áp dụng chính sách chất lượng và đo độ trôi so với ngân sách trôi.
- **LAB-04-08:** Xây dựng bộ giám sát sức khỏe định vị xuất bản `diagnostic_msgs` và trạng thái sức khỏe tóm tắt.
- **LAB-04-09 ☆:** Cài đặt chuyển giao trong/ngoài nhà với bản đồ đã geo-reference.

### Sản phẩm bàn giao

- Sơ đồ kiến trúc định vị và bảng sở hữu TF.
- Cấu hình sensor-fusion hoạt động với covariance có biện minh.
- Bảng chính sách chất lượng GNSS và cách suy ra ngân sách trôi.
- Báo cáo kiểm thử suy giảm và phục hồi GNSS.

### Hoạt động track

- **T3:** Ground truth cho thử nghiệm ngoài trời (RTK trên bộ thu độc lập, điểm mốc khảo sát hoặc máy toàn đạc).
- **T4:** Milestone capstone CM4.

### Đánh giá

Người học phải giải thích khác biệt giữa độ chính xác toàn cục và tính liên tục cục bộ, vì sao robot cần ước lượng odometry cục bộ ổn định ngay cả khi có GNSS, và ngân sách trôi cho nền tảng của mình được suy ra như thế nào.

---

## M05 — Điều hướng nâng cao: địa hình, ngoài trời và nhiệm vụ

**Thời lượng:** 4 tuần

### Mục tiêu học tập

- Xây dựng điều hướng vững chắc cho môi trường thay đổi và chưa biết một phần.
- Biểu diễn địa hình vượt ra ngoài occupancy grid phẳng và nối nó với Nav2.
- Phát hiện chướng ngại âm và bề mặt không đi được.
- Áp dụng quy tắc khả năng vượt địa hình theo lớp chuyển động.
- Thiết kế thực thi nhiệm vụ và phục hồi cấp tác vụ.

### Chủ đề

#### 5.1 Xử lý chướng ngại động

- Quan sát chướng ngại động; xóa và duy trì costmap.
- Khái niệm theo dõi chướng ngại (clustering, liên kết dữ liệu, dự đoán vận tốc không đổi).
- Dự đoán va chạm và time-to-collision.
- Quãng đường dừng như hàm của tốc độ, độ trễ và gia tốc phanh.
- Giới hạn tốc độ động.

#### 5.2 Biểu diễn địa hình

- Occupancy 2D so với bản đồ độ cao 2.5D so với bản đồ thể tích 3D.
- Phân đoạn mặt đất.
- Pháp tuyến bề mặt, độ dốc, độ gồ ghề và độ cao bậc.
- Lập bản đồ độ cao và grid map (cài đặt CPU và GPU).
- Chi phí vượt địa hình và độ tin cậy.

#### 5.3 Chướng ngại âm và bề mặt khó

- Hố, mép rơi, lề đường, mép cầu thang, mép bệ bốc dỡ.
- Phát hiện thiếu điểm phản hồi mặt đất và bóng che khuất.
- Giới hạn hình học cảm biến để nhìn chướng ngại âm khi di chuyển nhanh.
- Thực vật (cỏ đi được nhưng trông như chướng ngại), nước, kính và bề mặt phản xạ.

#### 5.4 Nối địa hình với Nav2

- Custom costmap layer đọc grid map hoặc bản đồ khả năng vượt.
- Tách địa hình "lethal" khỏi địa hình "tốn chi phí".
- Speed filter điều khiển bởi lớp địa hình.
- Khi nào costmap 2D là không đủ và nên làm gì.

#### 5.5 Khả năng vượt địa hình theo lớp chuyển động

| Profile | Ràng buộc địa hình chính |
|---|---|
| P-DD / P-OM | Dung sai bậc và khe nhỏ; nhạy với ma sát sàn và mảnh vụn |
| P-SS | Có thể vượt chướng ngại và dốc lớn hơn; quay trên nền ma sát cao tốn kém và hỏng bề mặt |
| P-AK | Giới hạn dốc, khoảng sáng gầm, bán kính tối thiểu ở lối hẹp |
| P-LG | Độ cao bậc, chất lượng điểm đặt chân, khoảng hở thân, dốc theo chế độ dáng đi; giới hạn tốc độ theo lớp địa hình; cầu thang chỉ khi nhà sản xuất hỗ trợ ☆ khái niệm lập kế hoạch bước chân |

#### 5.6 Điều hướng ngoài trời

- Điều hướng waypoint GNSS; tuyến toàn cục so với quỹ đạo cục bộ.
- Hành lang tuyến và geofencing (keepout filter).
- Tránh chướng ngại cục bộ ngoài trời.
- Hành vi khi GNSS suy giảm (dùng chính sách chất lượng của M04).
- Ảnh hưởng của thời tiết và ánh sáng lên cảm nhận.

#### 5.7 Thực thi nhiệm vụ

- Chuỗi waypoint và nhiệm vụ vòng lặp.
- Tạm dừng, tiếp tục, hủy và quay về home.
- Máy trạng thái nhiệm vụ (trạng thái và chuyển trạng thái tường minh).
- Phục hồi cấp tác vụ và báo lên người vận hành.
- Duy trì nhiệm vụ qua các lần khởi động lại.
- Nhiệm vụ nhận biết pin: dự trữ năng lượng, docking/sạc ☆.
- Phản hồi cho robot và người vận hành.

### Lab thực hành

- **LAB-05-01:** Thêm chướng ngại động vào mô phỏng điều hướng; đo quãng đường dừng và khoảng cách tối thiểu.
- **LAB-05-02:** Tạo bản đồ độ cao từ dữ liệu cảm biến 3D.
- **LAB-05-03:** Tính chi phí vượt địa hình từ độ dốc, độ gồ ghề và độ cao bậc.
- **LAB-05-04 [P]:** Viết custom costmap layer đưa chi phí vượt địa hình vào Nav2; kiểm thử trên dốc, lề đường và hố.
- **LAB-05-05:** Phát hiện chướng ngại âm (mép rơi) trong mô phỏng và trên dữ liệu ghi; đo tầm phát hiện.
- **LAB-05-06:** Mô phỏng suy giảm RTK trong tuyến ngoài trời và kiểm chứng chính sách chất lượng từ đầu đến cuối.
- **LAB-05-07:** Cài đặt máy trạng thái nhiệm vụ lặp waypoint với tạm dừng, tiếp tục, hủy và quay về home.
- **LAB-05-08 ☆:** Nhiệm vụ nhận biết pin với quay về đế sạc.

### Sản phẩm bàn giao

- Nguyên mẫu nhận biết địa hình kết nối với Nav2.
- Kế hoạch kiểm thử điều hướng ngoài trời.
- Đặc tả máy trạng thái nhiệm vụ (trạng thái, sự kiện, chuyển trạng thái, timeout).
- Ma trận chế độ lỗi và phục hồi.

### Hoạt động track

- **T1:** Thêm mối nguy về địa hình, chướng ngại âm và ngoài trời vào sổ mối nguy.
- **T2:** Đo chi phí tính toán của lập bản đồ địa hình trên máy tính đích; quyết định đặt trên CPU hay GPU.
- **T4:** Milestone capstone CM5.

### Đánh giá

Người học phải giải thích vì sao costmap Nav2 2D đơn thuần không đủ để đảm bảo vượt địa hình an toàn cho lớp robot của mình, chứng minh lớp địa hình của mình thay đổi hành vi ra sao, và nêu điều kiện mà việc phát hiện chướng ngại âm của mình không còn đáng tin.

---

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

---

## M07 — Phát triển sản phẩm robot tự hành

**Thời lượng:** 3 tuần

### Mục tiêu học tập

- Biến nguyên mẫu điều hướng thành hệ thống cấp sản phẩm hỗ trợ nhiều loại robot.
- Định nghĩa giao diện ổn định giữa phần mềm robot và ứng dụng bên ngoài.
- Xây dựng kiểm thử nghiệm thu lặp lại được.
- Duy trì truy vết giữa yêu cầu, thiết kế, cài đặt và kiểm thử.

### Chủ đề

#### 7.1 Kiến trúc sản phẩm

- Trừu tượng hóa phần cứng và profile năng lực robot (Platform Profile dưới dạng cấu hình máy đọc được).
- Ranh giới dịch vụ điều hướng.
- Mission API; API trạng thái và telemetry.
- Quản lý cấu hình theo mẫu robot, theo từng đơn vị và theo từng site.
- Tương thích và quản lý phiên bản (semantic versioning, ngừng hỗ trợ API).

#### 7.2 Giao diện bên ngoài và tích hợp Mission Control

- Công nghệ giao diện: ROS 2 action/service, rosbridge, Foxglove WebSocket, gRPC, REST/WebSocket; chọn một và tài liệu hóa lý do.
- Chọn bản đồ và metadata bản đồ (định dạng, gốc, geo-reference, phiên bản).
- Hiển thị tư thế robot, tạo nhiệm vụ waypoint bằng click và ngữ nghĩa nhiệm vụ vòng lặp.
- Tải lên và kiểm tra hợp lệ nhiệm vụ.
- Trạng thái thực thi nhiệm vụ; tạm dừng, tiếp tục và hủy.
- Báo cáo lỗi và phục hồi.
- Xác thực và phân quyền cho điều khiển từ xa.

#### 7.3 Kỹ thuật chất lượng

- Yêu cầu và tiêu chí nghiệm thu.
- Kiểm thử đơn vị, tích hợp, mô phỏng, HIL và hiện trường.
- Benchmark hiệu năng: tỉ lệ điều hướng thành công, sai số định vị, thời gian hoàn thành nhiệm vụ, tỉ lệ phục hồi, quãng đường trung bình giữa các lần can thiệp.
- Regression và quản lý phát hành.

#### 7.4 Tài liệu và vận hành

- Architecture decision record (ADR).
- Quy trình cài đặt và nâng cấp.
- Sổ tay vận hành và quy trình đưa vào hoạt động tại site mới (lập bản đồ site, thiết lập vùng keepout).
- Quy trình bảo trì và hiệu chuẩn.
- Hướng dẫn khắc phục sự cố.
- Thu thập dữ liệu hiện trường và báo cáo sự cố.
- Ghi chú phát hành.

### Lab thực hành

- **LAB-07-01:** Định nghĩa hợp đồng API điều hướng và nhiệm vụ của robot (có phiên bản).
- **LAB-07-02:** Cài đặt kiểm tra hợp lệ nhiệm vụ (waypoint tới được, nằm trong geofence, trong giới hạn nền tảng).
- **LAB-07-03:** Kết nối trạng thái nhiệm vụ với giao diện người dùng.
- **LAB-07-04:** Chạy cùng một mission API trên hai Platform Profile (chấp nhận mô phỏng cho profile thứ hai).
- **LAB-07-05:** Xây dựng báo cáo kiểm thử nghiệm thu.
- **LAB-07-06:** Đóng gói bản phát hành kèm cấu hình và metadata phiên bản.

### Sản phẩm bàn giao

- Tài liệu kiến trúc cấp sản phẩm.
- Đặc tả API điều hướng và nhiệm vụ.
- Kế hoạch và báo cáo kiểm thử nghiệm thu.
- Hướng dẫn triển khai, đưa vào hoạt động và bảo trì.

### Hoạt động track

- **T1:** Tóm tắt hồ sơ an toàn (safety case) cho capstone.
- **T4:** Các milestone capstone CM7 và CM8.

### Đánh giá

Một kỹ sư mới phải cài đặt được hệ thống, đưa vào hoạt động tại một site mới, chạy một nhiệm vụ chuẩn, kiểm tra trạng thái và chẩn đoán lỗi thường gặp, chỉ bằng tài liệu.

---

# 5. Các track xuyên suốt

## T1 — Kỹ thuật an toàn

An toàn không phải là module đặt ở cuối. Nó được xây dần suốt chương trình.

**Chủ đề**

- Nhận diện mối nguy và đánh giá rủi ro: sổ mối nguy, FMEA, STPA (khái niệm).
- An toàn nhiều lớp: E-stop phần cứng độc lập với ROS, cảm biến hoặc bumper an toàn khi cần, dừng bảo vệ của nhà sản xuất, Collision Monitor phần mềm, giới hạn tốc độ ở mức điều hướng.
- Quãng đường dừng: `d = v·t_trễ + v² / (2·a_phanh)` cộng biên độ an toàn; đo trên robot thật.
- Watchdog ở mọi giao diện (timeout lệnh, heartbeat tới người vận hành, độ mới của cảm biến).
- Hành vi khi mất liên lạc, pin yếu, mất định vị và hỏng cảm biến.
- Trạng thái an toàn theo nền tảng: dừng và giữ (bánh), dừng trên dốc bằng phanh (xích/Ackermann), đứng hoặc ngồi (robot chân).
- Ghi đè thủ công và bàn giao cho người vận hành.
- Tiêu chuẩn áp dụng (xác định các tiêu chuẩn liên quan thị trường và ứng dụng của bạn, ví dụ ISO 3691-4 cho xe công nghiệp không người lái, ISO 13482 cho robot chăm sóc cá nhân, ISO 13849 / IEC 61508 cho khái niệm an toàn chức năng). Giáo trình này không thay thế đánh giá an toàn có chứng nhận.

**Hoạt động theo module**

| Module | Hoạt động an toàn |
|---|---|
| M00 | Bắt đầu sổ mối nguy |
| M03 | Đo quãng đường dừng; định nghĩa vùng Collision Monitor; đường E-stop phần mềm |
| M04 | Hành vi khi mất định vị |
| M05 | Mối nguy về địa hình, chướng ngại âm và ngoài trời |
| M06 | Kiểm chứng chèn lỗi; thử E-stop phần cứng |
| M07 | Tóm tắt hồ sơ an toàn |

**Sản phẩm bàn giao:** sổ mối nguy, danh sách chức năng an toàn kèm kết quả kiểm chứng, tóm tắt hồ sơ an toàn.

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

## T3 — Đánh giá, dataset và ground truth

**Chỉ số**

| Lĩnh vực | Chỉ số | Công cụ / phương pháp |
|---|---|---|
| Odometry / SLAM | ATE, RPE (tịnh tiến và quay), trôi trên 100 m | `evo` |
| Định vị | Sai số vị trí và hướng so với ground truth; thời gian hội tụ; tỉ lệ thất bại | Script riêng + ground truth |
| Bản đồ | Sai số cloud-to-cloud, độ dày tường, nhất quán vòng | CloudCompare hoặc script |
| Điều hướng | Tỉ lệ thành công, thời gian hoàn thành, tỉ lệ độ dài đường đi, sai số bám, khoảng hở tối thiểu, số lần can thiệp trên km | Bộ chạy kịch bản |
| An toàn | Quãng đường dừng, thời gian phản ứng E-stop | Đo trên phần cứng |
| Thời gian chạy | Độ trễ, CPU, GPU, RAM | Công cụ tracing |

**Lựa chọn ground truth**

- Trong nhà: motion capture, điểm mốc khảo sát, máy toàn đạc, bản đồ offline chất lượng cao.
- Ngoài trời: RTK trên bộ thu độc lập, điểm kiểm tra khảo sát, máy toàn đạc.

**Dataset**

- Dataset công khai có ground truth phù hợp cảm biến của bạn (ví dụ KITTI, Newer College, Hilti SLAM Challenge, M2DGR; kiểm tra giấy phép và độ khớp cảm biến).
- Dataset riêng: ít nhất một chuỗi trong nhà và một chuỗi ngoài trời cho mỗi Platform Profile, kèm hiệu chuẩn và ground truth, được lập danh mục trong repository.

**Quy tắc:** mọi báo cáo phải liệt kê chỉ số, phương pháp, dataset và số lần chạy. Báo cáo trung bình, độ phân tán và trường hợp xấu nhất, không chỉ lần chạy tốt nhất.

## T4 — Các milestone capstone

| Milestone | Sau | Trạng thái capstone |
|---|---|---|
| CM0 | M00 | Platform Profile v1, URDF, cây TF, bag đầu tiên đã ghi |
| CM1 | M01 | Bộ lọc và công cụ pose graph tự viết đã kiểm chứng trên dữ liệu tổng hợp |
| CM2 | M02 | Cảm biến chạy trên máy tính đích; bản đồ LIO/SLAM của site thử nghiệm kèm ATE/RPE |
| CM3 | M03 | Nav2 chạy trên nền tảng (mô phỏng và thật); Motion Command Adapter có timeout; đã đo quãng đường dừng |
| CM4 | M04 | Định vị hợp nhất trong và ngoài nhà; chính sách chất lượng GNSS đã cài đặt |
| CM5 | M05 | Lớp địa hình trong Nav2; máy trạng thái nhiệm vụ; thử nghiệm tuyến ngoài trời |
| CM6 | M06 | Stack đã triển khai với chẩn đoán, xử lý lỗi và regression CI |
| CM7 | M07 | Tích hợp Mission API và giao diện người dùng |
| CM8 | M07 | Kiểm thử nghiệm thu đã thực hiện và ghi tài liệu |

---

# 6. Các dự án thực hành chủ đạo

Các dự án tạo thành danh mục năng lực tích lũy.

| ID | Dự án | Kết quả chính | Module |
|---|---|---|---|
| P01 | Bộ công cụ biến đổi tọa độ | Phép toán SE(3), quaternion và frame đáng tin cậy, có test | M00 |
| P02 | Kiểm tra cảm biến ROS 2 | Topic cảm biến, TF, QoS và quy trình rosbag | M00 |
| P03 | Bộ công cụ ước lượng | EKF/ESKF, particle filter, pose graph, phân tích NEES/NIS | M01 |
| P04 | Đăng ký point cloud | Thí nghiệm ICP/NDT và chỉ số căn chỉnh | M01–M02 |
| P05 | Lập bản đồ LiDAR-Inertial | LIO tái lập được trên dữ liệu công khai và riêng, kèm ATE/RPE | M02 |
| P06 | Stack Nav2 theo nền tảng | Điều hướng mô phỏng hoàn chỉnh cho profile của người học, kèm nghiên cứu planner/controller | M03 |
| P07 | Motion Command Adapter | Giao diện Nav2-sang-chuyển-động-robot có giới hạn, timeout và chế độ | M03 |
| P08 | Fusion định vị | Hợp nhất odometry nền tảng, IMU, LiDAR và GNSS | M04 |
| P09 | Xử lý suy giảm GNSS | Chính sách chất lượng, ngân sách trôi và phục hồi | M04–M05 |
| P10 | Nhận biết địa hình | Lớp độ cao, khả năng vượt và chướng ngại âm trong Nav2 | M05 |
| P11 | Bộ máy thực thi nhiệm vụ | Vòng lặp waypoint và máy trạng thái phục hồi | M05 |
| P12 | Triển khai và độ tin cậy | Stack đã triển khai, chẩn đoán, chèn lỗi, regression CI | M06 |
| P13 | Tích hợp Mission Control | Quy trình nhiệm vụ đầu-cuối trên hai profile nền tảng | M07 |

Mỗi dự án cần có:

- Yêu cầu và giả định (có ID).
- Platform Profile đã dùng.
- Sơ đồ kiến trúc.
- Mã nguồn và hướng dẫn build.
- Tệp cấu hình ghim phiên bản.
- Dữ liệu kiểm thử.
- Kết quả đo (chỉ số, phương pháp, dataset, số lần chạy).
- Hạn chế đã biết.
- Phân tích lỗi.
- Hướng dẫn tái lập.

---

# 7. Capstone — Robot di động tự hành

## 7.1 Lựa chọn nền tảng

Người học chọn một Platform Profile cho capstone. Các cấu hình tham chiếu:

| Thành phần | Tham chiếu A: bánh / xích | Tham chiếu B: robot chân |
|---|---|---|
| Chuyển động | P-DD hoặc P-SS (chấp nhận cả P-AK và P-OM) | P-LG (quadruped) |
| Máy tính điều hướng chính | Lớp Jetson Orin NX hoặc x86 | Lớp Jetson Orin Nano Super / Orin NX |
| Hệ điều hành / middleware | Ubuntu 22.04 + ROS 2 Humble (hoặc 24.04 + Jazzy) | như nhau |
| LiDAR 3D | Livox Mid-360 hoặc tương đương | Livox Mid-360 hoặc tương đương |
| Camera độ sâu | Tùy chọn (RGB-D hoặc stereo) | Intel RealSense D435i hoặc tương đương |
| IMU | IMU riêng hoặc IMU tích hợp LiDAR | IMU của robot và/hoặc IMU riêng |
| Odometry | Encoder bánh/xích | Odometry chân / ước lượng trạng thái của nhà sản xuất |
| Định vị toàn cục | GNSS/RTK (khuyến nghị hai anten để lấy heading) | GNSS/RTK |
| Giao diện chuyển động | Bộ điều khiển động cơ / ECU xe qua CAN hoặc serial | API locomotion của nhà sản xuất |
| An toàn | E-stop phần cứng; bumper hoặc scanner an toàn nếu cần | E-stop phần cứng; dừng bảo vệ của nhà sản xuất |
| Trực quan hóa | RViz2, Foxglove và Robot Mission Control | như nhau |

Đây là các cấu hình tham chiếu, không phải danh mục vật tư bắt buộc. Xác nhận ngân sách tính toán (T2) phù hợp với cảm biến và thuật toán đã chọn.

## 7.2 Kiến trúc logic

```text
+------------------------------------------------------+
|                 Robot Mission Control                |
|     Bản đồ / Tư thế robot / Nhiệm vụ / Telemetry     |
+---------------------------+--------------------------+
                            |
                  Mission & Telemetry API
                            |
+---------------------------v--------------------------+
|                 Quản lý nhiệm vụ                     |
| Waypoint / Vòng lặp / Dừng / Tiếp tục / Về home / Pin|
+---------------------------+--------------------------+
                            |
+---------------------------v--------------------------+
|                 Lớp điều hướng                       |
|  Nav2 Planner / Controller / Costmap / BT /          |
|  Lớp địa hình / Collision Monitor                    |
+---------------------------+--------------------------+
                            |
                  Motion Command Adapter
                            |
+---------------------------v--------------------------+
|              Giao diện chuyển động robot             |
|  Driver động cơ | ECU xe | API locomotion robot chân |
|  Giới hạn / Chế độ / Watchdog                        |
+---------------------------+--------------------------+
                            |
+---------------------------v--------------------------+
|                    Phần cứng robot                   |
|  Động cơ / Bánh / Xích / Chân / Hệ thống an toàn     |
+------------------------------------------------------+

Cảm biến:
  LiDAR 3D ---------------+
  Camera / Độ sâu --------+
  IMU --------------------+--> Cảm nhận / SLAM / Định vị ---> Điều hướng
  Odometry bánh/xích/chân -+
  GNSS / RTK -------------+

Chuỗi an toàn độc lập:
  E-stop phần cứng / Cảm biến an toàn ---> Nguồn động cơ / Dừng bảo vệ (bỏ qua ROS)
```

## 7.3 Các lớp chức năng

### Lớp A — Cảm biến và cảm nhận

- Thu nhận dữ liệu LiDAR, camera, IMU, odometry và GNSS.
- Kiểm tra timestamp, frame ID và độ mới của dữ liệu.
- Áp dụng extrinsic và tự lọc.
- Phát hiện chướng ngại dương và âm; ước lượng hình học địa hình.
- Xuất bản chẩn đoán và sức khỏe cảm biến.

### Lớp B — Lập bản đồ và định vị

- Xây dựng, nạp, quản lý phiên bản và geo-reference bản đồ.
- Ước lượng chuyển động cục bộ liên tục (odometry nền tảng + IMU + LIO).
- Ước lượng tư thế toàn cục (định vị theo bản đồ và/hoặc GNSS).
- Áp dụng chính sách chất lượng GNSS và ngân sách trôi.
- Xử lý chuyển tiếp trong/ngoài nhà.
- Phát hiện định vị suy giảm; duy trì quyền sở hữu TF nhất quán.

### Lớp C — Điều hướng

- Lập đường đi toàn cục phù hợp động học của nền tảng.
- Sinh lệnh chuyển động cục bộ trong giới hạn.
- Tránh chướng ngại và địa hình không đi được.
- Áp dụng ràng buộc tốc độ và an toàn.
- Xử lý đường bị chặn và phục hồi bằng hành vi phù hợp nền tảng.

### Lớp D — Giao diện chuyển động

- Chuyển ý định điều hướng thành lệnh riêng của robot.
- Áp dụng giới hạn động học, động lực học và chế độ (dáng đi, chế độ lái).
- Xử lý timeout lệnh và yêu cầu dừng.
- Báo cáo trạng thái chuyển động và lỗi.

### Lớp E — Quản lý nhiệm vụ

- Lưu và kiểm tra hợp lệ nhiệm vụ.
- Thực thi nhiệm vụ vòng lặp; tạm dừng, tiếp tục, hủy và quay về.
- Quản lý dự trữ pin.
- Báo cáo tiến độ và lý do thất bại; phối hợp với giao diện người vận hành.

### Lớp S — An toàn độc lập

- E-stop phần cứng và cảm biến an toàn hoạt động không cần ROS.
- Watchdog giữa các lớp.

## 7.4 Quy tắc kiến trúc then chốt: tách ước lượng toàn cục và cục bộ

Một robot ngoài trời vững chắc không được phụ thuộc hoàn toàn vào RTK Fixed cho mọi chuyển động. Kiến trúc tách:

- **Tham chiếu toàn cục:** vị trí GNSS/RTK, bản đồ đã geo-reference và tuyến toàn cục.
- **Ước lượng cục bộ liên tục:** odometry nền tảng, IMU và LiDAR/visual odometry.
- **Cảm nhận chướng ngại cục bộ:** LiDAR và camera.
- **Thực thi chuyển động:** giao diện chuyển động của robot và bộ điều khiển mức thấp.

Khi chất lượng toàn cục suy giảm, hệ thống áp dụng chính sách chất lượng GNSS (M04, mục 4.5): có thể tiếp tục trong ngân sách trôi, giảm tốc, dừng ở điểm an toàn, hoặc yêu cầu người vận hành can thiệp. Tuyệt đối không được âm thầm coi một vị trí toàn cục không đáng tin là chính xác.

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

---

# 8. Ma trận truy vết

| Module | Lab | Dự án | Milestone capstone | Kiểm thử nghiệm thu |
|---|---|---|---|---|
| M00 | LAB-00-01 … 06 | P01, P02 | CM0 | — (hỗ trợ tất cả) |
| M01 | LAB-01-01 … 07 | P03, P04 | CM1 | CAP-001, CAP-013 |
| M02 | LAB-02-01 … 08 | P04, P05 | CM2 | CAP-001, CAP-014 |
| M03 | LAB-03-01 … 09 | P06, P07 | CM3 | CAP-003, CAP-008, CAP-015, kiểm thử theo nền tảng |
| M04 | LAB-04-01 … 09 | P08, P09 | CM4 | CAP-002, CAP-004 … 007, CAP-013 |
| M05 | LAB-05-01 … 08 | P09, P10, P11 | CM5 | CAP-008 … 010, CAP-012, CAP-016, kiểm thử theo nền tảng |
| M06 | LAB-06-01 … 07 | P12 | CM6 | CAP-011, CAP-014, CAP-017 |
| M07 | LAB-07-01 … 06 | P13 | CM7, CM8 | Tất cả (thực hiện và báo cáo) |
| T1 | — | — | Tất cả | CAP-008, CAP-009, CAP-014 … 016 |

Yêu cầu của capstone phải được viết kèm ID (ví dụ `REQ-LOC-003`) và liên kết tới tài liệu thiết kế, mã nguồn và kiểm thử nghiệm thu trong repository (Mục 13).

---

# 9. Khung đánh giá

| Lĩnh vực đánh giá | Trọng số |
|---|---:|
| Lý thuyết và toán học | 20% |
| Cài đặt và lập trình | 25% |
| Phân tích mã nguồn | 15% |
| Dự án thực hành và số đo | 25% |
| Kỹ thuật an toàn (T1) | 5% |
| Tài liệu kỹ thuật | 10% |
| **Tổng** | **100%** |

### Thang rubric (áp dụng cho từng lĩnh vực)

| Mức | Mô tả |
|---|---|
| 4 — Chuyên gia | Giải thích và sửa đổi được hệ thống; lường trước chế độ lỗi; kết quả được hỗ trợ bởi số đo có ý nghĩa thống kê |
| 3 — Thành thạo | Cài đặt và tích hợp đúng; đo kết quả bằng phương pháp hợp lý |
| 2 — Đang phát triển | Chạy được hệ tham chiếu và đổi tham số; ít đo lường |
| 1 — Mới bắt đầu | Làm theo hướng dẫn nhưng không giải thích hay gỡ lỗi được |

### Tiêu chí hoàn thành

- Điểm tổng: tối thiểu 75/100.
- Mỗi module lõi: tối thiểu 60/100.
- Hoàn thành mọi lab lõi; mọi lab [P] hoàn thành trên Platform Profile của người học.
- Các kiểm thử nghiệm thu capstone đã thực hiện với bảng chỉ số điền đủ và kết quả có tài liệu.
- Sổ mối nguy đầy đủ; không còn vấn đề an toàn nghiêm trọng chưa giải quyết trong capstone.

### Bằng chứng yêu cầu cho mỗi module

1. Ghi chú giải thích khái niệm bằng lời của người học.
2. Ghi chú đọc mã nguồn (chuẩn ở Mục 13.3).
3. Cài đặt hoạt động hoặc thí nghiệm tái lập được.
4. Kết quả kiểm thử và số đo (chỉ số, phương pháp, dataset, số lần chạy).
5. Các trường hợp lỗi và bài học rút ra.

---

# 10. Phần mềm và bộ công cụ khuyến nghị

| Lĩnh vực | Công cụ khuyến nghị |
|---|---|
| Hệ điều hành | Ubuntu 22.04 (mục tiêu chuyển: 24.04) |
| Middleware | ROS 2 Humble (mục tiêu chuyển: Jazzy) |
| Ngôn ngữ | C++17 (chính), Python 3 (hỗ trợ) |
| Build và test | colcon, CMake, gtest, pytest, `launch_testing` |
| Trực quan hóa | RViz2, Foxglove |
| Mô phỏng | Gazebo (phiên bản đi cùng bản phân phối ROS 2 của bạn), với `ros_gz`; Isaac Sim ☆ |
| Đại số tuyến tính | Eigen |
| Point cloud | PCL, Open3D |
| Tối ưu | Ceres Solver, GTSAM |
| Nhóm Lie | Sophus, manif |
| SLAM 2D | SLAM Toolbox |
| Odometry / SLAM LiDAR 3D | FAST-LIO2 (bản port ROS 2), KISS-ICP, LIO-SAM (nhánh ROS 2); các hệ khác là mở rộng |
| Fusion định vị | robot_localization |
| Địa hình | grid_map, elevation mapping (bản CPU hoặc GPU) |
| Điều hướng | Nav2 |
| Behavior tree | BehaviorTree.CPP, Groot |
| Đánh giá | evo, CloudCompare |
| Thu thập dữ liệu | rosbag2 (khuyến nghị lưu trữ MCAP) |
| Profiling | ros2_tracing, perf, tegrastats (Jetson) |
| CI | GitHub Actions hoặc GitLab CI, Docker |
| Quản lý phiên bản | Git |

## 10.1 Kế hoạch vòng đời phần mềm

- ROS 2 Humble và Ubuntu 22.04 hết hỗ trợ tiêu chuẩn vào khoảng giữa năm 2027. Chương trình bắt đầu cuối 2026 sẽ kết thúc sát thời điểm đó.
- Cách tiếp cận khuyến nghị: học trên Humble nếu SDK của nhà sản xuất phần cứng hoặc board support package đòi hỏi; ngược lại cân nhắc bắt đầu trên Jazzy (Ubuntu 24.04).
- Nếu bắt đầu trên Humble, lên lịch một bài tập chuyển đổi ở M06 hoặc sau capstone: build stack trên Jazzy, ghi nhận thay đổi API (ví dụ thay đổi tham số và plugin Nav2, việc dùng `TwistStamped`), và chạy lại bộ regression.
- Kiểm tra hỗ trợ board nhúng (ví dụ phiên bản JetPack so với phiên bản Ubuntu) trước khi chọn.
- Xác minh tương thích của mọi package bên thứ ba với bản phân phối đích trước khi tích hợp. Các cài đặt nghiên cứu có thể cần port hoặc đổi phụ thuộc; ghi lại repository, nhánh và commit đã dùng.

---

# 11. Tài nguyên tham khảo

Dùng tài liệu chính thức trước, sau đó xem mã nguồn và bài báo nghiên cứu. Tình trạng repository thay đổi theo thời gian: xác minh nhánh hoặc bản port ROS 2 trước khi dùng.

### ROS 2 và Nav2

- Tài liệu ROS 2: https://docs.ros.org/en/humble/ và https://docs.ros.org/en/jazzy/
- Tài liệu Nav2: https://docs.nav2.org/
- Mã nguồn Nav2: https://github.com/ros-navigation/navigation2
- Thiết kế ROS 2: https://design.ros2.org/
- REP: https://www.ros.org/reps/rep-0000.html (REP-103, REP-105, REP-145)
- ros2_tracing: https://github.com/ros2/ros2_tracing

### SLAM, odometry và lập bản đồ

- SLAM Toolbox: https://github.com/SteveMacenski/slam_toolbox
- Cartographer: https://github.com/cartographer-project/cartographer
- RTAB-Map: https://github.com/introlab/rtabmap
- FAST-LIO: https://github.com/hku-mars/FAST_LIO
- LIO-SAM: https://github.com/TixiaoShan/LIO-SAM
- KISS-ICP: https://github.com/PRBonn/kiss-icp
- Point-LIO: https://github.com/hku-mars/Point-LIO
- FAST-LIVO2: https://github.com/hku-mars/FAST-LIVO2
- GLIM: https://github.com/koide3/glim
- ORB-SLAM3: https://github.com/UZ-SLAMLab/ORB_SLAM3
- Scan Context: https://github.com/gisbi-kim/scancontext

### Ước lượng, định vị và cấu trúc dữ liệu

- GTSAM: https://github.com/borglab/gtsam
- Ceres Solver: http://ceres-solver.org/
- robot_localization: https://github.com/cra-ros-pkg/robot_localization
- Point Cloud Library: https://pointclouds.org/
- grid_map: https://github.com/ANYbotics/grid_map
- elevation_mapping: https://github.com/ANYbotics/elevation_mapping
- elevation_mapping_cupy: https://github.com/leggedrobotics/elevation_mapping_cupy

### Đánh giá và công cụ

- evo: https://github.com/MichaelGrupp/evo
- Foxglove: https://foxglove.dev/

### Mô phỏng

- Gazebo: https://gazebosim.org/
- Tích hợp ROS 2 với Gazebo: https://github.com/gazebosim/ros_gz

### Sách giáo trình khuyến nghị

- Thrun, Burgard, Fox — *Probabilistic Robotics*.
- Barfoot — *State Estimation for Robotics*.
- Dellaert, Kaess — *Factor Graphs for Robot Perception*.
- Siegwart, Nourbakhsh, Scaramuzza — *Introduction to Autonomous Mobile Robots*.
- Lynch, Park — *Modern Robotics*.

---

# 12. Nhịp học hằng tuần đề xuất

| Hoạt động | Tỉ lệ đề xuất |
|---|---:|
| Lý thuyết và toán học | 20% |
| Đọc tài liệu và mã nguồn | 20% |
| Thực hành cài đặt | 35% |
| Kiểm thử và đo lường | 20% |
| Ghi chú và ôn tập | 5% |

Với mỗi chủ đề lớn:

1. Đọc tài liệu chính thức.
2. Vẽ kiến trúc và luồng dữ liệu.
3. Chạy bản cài đặt tham chiếu trên dataset công khai.
4. Xem mã nguồn.
5. Tự tái hiện một phần nhỏ.
6. Chạy trên Platform Profile của bạn.
7. Kiểm thử trường hợp bình thường và trường hợp lỗi.
8. Ghi số đo và kết luận.

---

# 13. Cấu trúc repository cơ sở tri thức

```text
slam-nav2-master-curriculum/
|
+-- README.md
+-- LEARNING-ROADMAP.md
+-- CURRICULUM.md
+-- CHANGELOG.md
|
+-- platform/
|   +-- profile.yaml            # Platform Profile đọc được bằng máy
|   +-- profile-sheet.md
|   +-- urdf/
|   +-- calibration/
|
+-- 00-foundations/
|   +-- lessons/  labs/  notes/
|
+-- 01-estimation-slam-math/
|   +-- lessons/  labs/  implementations/  notes/
|
+-- 02-lidar-visual-lio/
|   +-- lessons/  labs/  experiments/  configs/
|
+-- 03-nav2/
|   +-- lessons/  labs/  configurations/  behavior-trees/  motion-adapter/
|
+-- 04-localization-fusion/
|   +-- lessons/  labs/  configurations/  gnss-policy/
|
+-- 05-advanced-navigation/
|   +-- lessons/  labs/  terrain/  missions/
|
+-- 06-system-integration/
|   +-- lessons/  labs/  deployment/  diagnostics/  ci/
|
+-- 07-product-development/
|   +-- architecture/  api/  testing/  operations/
|
+-- tracks/
|   +-- t1-safety/              # sổ mối nguy, chức năng an toàn, safety case
|   +-- t2-hardware-compute/    # ghi chú bring-up, ngân sách tính toán
|   +-- t3-evaluation/          # script chỉ số, ground truth, danh mục dataset
|
+-- capstone/
|   +-- requirements/           # REQ-xxx có ID
|   +-- architecture/  adr/
|   +-- implementation/
|   +-- test-plans/  test-results/
|   +-- traceability.md
|
+-- datasets/                   # chỉ danh mục; tệp lớn lưu bên ngoài
+-- references/
+-- reports/
```

## 13.1 Chuẩn bài học

Mỗi bài học nên có:

- Phát biểu vấn đề.
- Mục tiêu học tập.
- Kiến thức tiên quyết.
- Giải thích toán học hoặc thuật toán.
- Kiến trúc hệ thống và luồng dữ liệu.
- Các phương trình và giả định chính.
- Cân nhắc theo nền tảng (chủ đề khác nhau thế nào giữa các Platform Profile).
- Tham chiếu mã nguồn.
- Chế độ lỗi và cách gỡ lỗi.
- Tóm tắt và câu hỏi kiểm tra kiến thức.

## 13.2 Chuẩn lab

Mỗi lab nên có:

- Mục tiêu.
- Platform Profile và phiên bản đã dùng.
- Điều kiện phần cứng và phần mềm.
- Hướng dẫn thiết lập.
- Dữ liệu đầu vào.
- Các bước thực hiện.
- Kết quả kỳ vọng.
- Tiêu chí đo (chỉ số, phương pháp, ngưỡng).
- Lỗi thường gặp.
- Sản phẩm nộp.

## 13.3 Chuẩn phân tích mã nguồn

Khi nghiên cứu một dự án mã nguồn mở, ghi lại:

1. Dự án giải quyết vấn đề gì?
2. Nó đưa ra giả định gì (cảm biến, chuyển động, môi trường, nền tảng)?
3. Các module chính và luồng thực thi là gì?
4. Đầu vào, đầu ra và giao diện là gì?
5. Các thuật toán nào được cài đặt?
6. Trạng thái được biểu diễn thế nào?
7. Lỗi và điều kiện suy giảm được xử lý ra sao?
8. Chi phí tính toán trên phần cứng đích là bao nhiêu?
9. Phần nào tái sử dụng được cho robot đích?
10. Cần thay đổi gì để dùng cho sản xuất (giấy phép, bảo trì, bản phân phối ROS 2, độ vững chắc)?

Tránh sao chép chú thích hoặc giải thích trong README để thay cho việc lần theo hành vi mã thực tế. Ưu tiên đường gọi đã kiểm chứng, hợp đồng dữ liệu, kiểm thử và hành vi đo được khi chạy.

---

# 14. Mục tiêu năng lực cuối cùng

Khi kết thúc giáo trình, người học có thể:

- Giải thích SLAM, định vị, sensor fusion và điều hướng từ các nguyên lý đầu tiên.
- Làm việc với SE(3), manifold, hệ tọa độ, bất định và ước lượng trạng thái, và kiểm tra tính nhất quán của bộ ước lượng.
- Đánh giá định lượng các hệ SLAM LiDAR, visual và LiDAR-inertial.
- Mô hình hóa và hiệu chuẩn odometry cho các lớp chuyển động khác nhau.
- Cấu hình và mở rộng ROS 2 Nav2, và chọn planner, controller và mô hình chuyển động phù hợp một robot cụ thể.
- Thiết kế kiến trúc định vị toàn cục/cục bộ vững chắc, gồm chuyển tiếp trong/ngoài nhà.
- Tích hợp GNSS/RTK với chính sách chất lượng và ngân sách trôi, mà không làm stack điều hướng phụ thuộc RTK Fixed mọi lúc.
- Hiểu giới hạn của điều hướng 2D và xây dựng lớp nhận biết địa hình, gồm chướng ngại âm.
- Thiết kế Motion Command Adapter an toàn cho giao diện chuyển động của robot bất kỳ.
- Xây dựng an toàn nhiều lớp và kiểm chứng bằng số đo.
- Xây dựng quy trình thực thi nhiệm vụ, chẩn đoán, kiểm thử, CI và triển khai.
- Tạo ra hệ thống phần mềm robot tự hành có thể bảo trì và kiểm thử, hỗ trợ nhiều hơn một loại robot.

---

# 15. Bảng thuật ngữ

| Thuật ngữ | Tiếng Việt | Ý nghĩa |
|---|---|---|
| SLAM | Định vị và lập bản đồ đồng thời | Ước lượng tư thế robot và bản đồ cùng lúc |
| Localization | Định vị | Ước lượng tư thế robot trong bản đồ hoặc frame đã biết |
| Odometry | Đo hành trình | Ước lượng chuyển động gia tăng từ bánh, xích, chân, IMU hoặc cảm biến |
| Drift | Trôi | Sai số tích lũy của ước lượng gia tăng |
| Loop closure | Đóng vòng | Nhận ra nơi đã đi qua để sửa độ trôi |
| Pose graph | Đồ thị tư thế | Đồ thị các tư thế nối bởi ràng buộc tương đối |
| Factor graph | Đồ thị nhân tử | Đồ thị các biến và ràng buộc xác suất |
| Covariance | Hiệp phương sai | Thước đo bất định của một ước lượng |
| Extrinsic calibration | Hiệu chuẩn ngoại | Tư thế tương đối giữa các cảm biến hoặc giữa cảm biến và robot |
| Intrinsic calibration | Hiệu chuẩn nội | Tham số bên trong của cảm biến (ví dụ tiêu cự camera) |
| Deskewing | Khử méo chuyển động | Hiệu chỉnh một lần quét theo chuyển động trong lúc thu nhận |
| Degeneracy | Suy biến | Hình học hoặc chuyển động khiến một số hướng không quan sát được |
| Costmap | Bản đồ chi phí | Lưới chi phí di chuyển dùng trong Nav2 |
| Inflation | Vùng đệm | Chi phí cộng quanh chướng ngại để giữ khoảng hở |
| Footprint | Đường bao robot | Đường bao dùng kiểm tra va chạm |
| Holonomic | Toàn hướng (holonomic) | Di chuyển được theo mọi hướng phẳng độc lập với heading |
| Traversability | Khả năng vượt địa hình | Mức độ an toàn và dễ dàng khi đi qua địa hình |
| Negative obstacle | Chướng ngại âm | Hố, mép rơi hoặc cạnh thấp hơn mặt đất |
| RTK Fixed / Float | RTK Fixed / Float | Nghiệm RTK độ chính xác cao (nguyên nhị phân đã cố định) / giảm độ chính xác |
| Correction age | Tuổi dữ liệu hiệu chỉnh | Thời gian từ lần nhận hiệu chỉnh RTK gần nhất |
| Lever arm | Cánh tay đòn (anten) | Độ lệch từ base robot tới anten GNSS |
| Drift budget | Ngân sách trôi | Quãng đường cho phép chỉ bằng ước lượng cục bộ trước khi dừng |
| Behavior tree | Cây hành vi | Cấu trúc điều phối tác vụ phân cấp dùng trong Nav2 |
| Watchdog | Bộ giám sát thời gian | Bộ đếm kích hoạt hành động an toàn khi cập nhật ngừng |
| E-stop | Dừng khẩn cấp | Dừng khẩn cấp |
| Hazard log | Sổ mối nguy | Hồ sơ mối nguy, rủi ro và biện pháp giảm thiểu đã nhận diện |
| ATE / RPE | Sai số quỹ đạo tuyệt đối / tương đối | Chỉ số chuẩn đo độ chính xác quỹ đạo |
| Ground truth | Dữ liệu chuẩn | Phép đo tham chiếu dùng để đánh giá độ chính xác |
| HIL | Kiểm thử phần cứng trong vòng lặp | Kiểm thử phần mềm với các thành phần phần cứng thật |

---

## Nguyên tắc kết

Mục tiêu không phải là trở nên thành thạo việc khởi chạy các package SLAM và Nav2. Mục tiêu là hiểu mô hình bên trong, giả định, chế độ lỗi và giao diện của chúng đủ sâu để xây dựng, gỡ lỗi, thích nghi và kiểm chứng một hệ thống robot tự hành, thuộc bất kỳ lớp chuyển động nào, trong thế giới thực, và chứng minh bằng số đo rằng nó an toàn và hoạt động.

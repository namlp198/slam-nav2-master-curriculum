# Giáo trình SLAM & Nav2 Master Curriculum

**Phiên bản:** 1.2
**Ngày ban hành:** 2026-12-16
**Loại chương trình:** Lộ trình Làm chủ Kỹ thuật Robotics (Robotics Engineering Mastery Track)
**Nền tảng mục tiêu:** Robot tự hành di động (AMR/AGV/UGV) thuộc mọi lớp cơ cấu di chuyển: vi sai hai bánh (differential drive), trượt quay / bánh xích (skid-steer / tracked), dẫn hướng kiểu ô tô (Ackermann), toàn hướng (omnidirectional — bánh mecanum hoặc omni), và robot có chân (legged)
**Thời lượng tham chiếu:** 36 tuần nội dung cốt lõi (có lộ trình tăng tốc 32 tuần nếu đã đáp ứng chuẩn đầu vào về ROS 2 & C++/Eigen), cộng thêm các chủ đề mở rộng tùy chọn
**Nền tảng phần mềm cốt lõi:** Ubuntu 24.04 LTS + ROS 2 Jazzy Jalisco (kèm lộ trình tương thích ngược về Ubuntu 22.04 LTS + ROS 2 Humble khi phần cứng bắt buộc), C++17/20, Python 3

---

# 0. Kiểm Soát Tài Liệu

## 0.1 Nhật ký thay đổi (Change log)

| Phiên bản | Ngày | Tóm tắt thay đổi |
|---|---|---|
| 1.0 | — | Phiên bản đầu tiên, tập trung vào đồ án cuối khóa cho robot bốn chân (quadruped). |
| 1.1 | 2026-12-15 | Chuyển sang thiết kế độc lập nền tảng (platform-agnostic) với hệ thống Hồ sơ Nền tảng Robot (Robot Platform Profile) cho 5 lớp cơ cấu di chuyển. Bổ sung đo hành trình (odometry) đặc thù theo từng nền tảng (bánh xe, bánh xích, động học chân), lựa chọn bộ lập kế hoạch (planner) và bộ điều khiển (controller) trong Nav2 theo mô hình chuyển động, toán học LIO (ESKF/IEKF, đa tạp, tiền tích phân IMU, kiểm định tính nhất quán), đánh giá định lượng (ATE/RPE, dữ liệu chuẩn ground truth, tập dữ liệu), lớp bản đồ chi phí khả năng vượt địa hình (traversability costmap layer), chướng ngại âm (negative obstacles), chuyển tiếp trong nhà / ngoài trời, vận hành GNSS/RTK và bảng trạng thái suy giảm tín hiệu, mạch kỹ thuật an toàn xuyên suốt, mạch khởi tạo phần cứng và ngân sách tính toán sớm, tối ưu hiệu năng ROS 2, CI và kiểm thử hồi quy bằng rosbag, quản lý bản đồ dài hạn, các cột mốc đồ án (capstone milestones), ma trận truy vết, biểu mẫu chỉ tiêu nghiệm thu, kế hoạch vòng đời phần mềm và bảng thuật ngữ. Phân loại rõ nội dung cốt lõi (Core) và mở rộng (Stretch). |
| 1.2 | 2026-12-16 | Đưa **Ubuntu 24.04 + ROS 2 Jazzy** lên làm nền tảng mặc định trước thời điểm Humble hết hạn hỗ trợ vào tháng 5/2027 (giữ Humble làm phương án tương thích phần cứng BSP/SDK). Cân đối lại nhịp độ học chuẩn từ 32 lên **36 tuần** (+4 tuần phân bổ vào M00, M04, M05, M06) đồng thời giữ nhánh tăng tốc 32 tuần. Bổ sung **hai Chế độ Thực thi (Mode H: Phần cứng đầy đủ vs. Mode S: Mô phỏng + Dữ liệu thực địa)** giúp người tự học chưa có trạm RTK/bãi thử ngoài trời vẫn có lộ trình hoàn thành chặt chẽ. Liên kết trực tiếp từng **Dự án Tổng hợp (P01–P13)** với nhóm **Bài Lab** cấu thành để loại bỏ khối lượng làm lặp lại. Bổ sung **Dải giá trị tham chiếu mẫu (Reference Baselines)** bên cạnh các ô `<TBD>` trong bảng Chính sách GNSS và Nghiệm thu Đồ án. Thêm **Bảng mức độ sẵn sàng gói ROS 2** cho Định vị bản đồ 3D (M04) và Địa hình 2.5D (M05), bổ sung chủ đề **Khả năng vượt địa hình ngữ nghĩa & thị giác (☆)** cho cỏ/nước/kính. Nâng trọng số điểm **Kỹ thuật An toàn (T1)** từ 5% lên 10% kèm điều kiện đạt bắt buộc. Nâng cấp sơ đồ kiến trúc sang Mermaid và mở rộng bảng thuật ngữ. Khi đưa vào repo đã đính chính so với bản thảo: trạng thái mặc định của `TwistStamped` trên Jazzy, mức hỗ trợ của `rmw_zenoh` và `Route Server`, công thức hình học chướng ngại âm, tầm phát hiện mẫu; giữ lại các lớp chức năng capstone, tiêu chí hoàn thành và tài liệu tham khảo của 1.1. |

## 0.2 Hướng dẫn sử dụng tài liệu

- Nội dung **Cốt lõi (Core)** là bắt buộc để hoàn thành chương trình. Nội dung **Mở rộng (Stretch — đánh dấu ☆)** là tùy chọn, có thể học sau khi hoàn tất phần cốt lõi hoặc dùng thay thế cho các mục không áp dụng trực tiếp cho nền tảng robot của người học.
- **Khai báo Chế độ Thực thi (Execution Mode):** Ngay khi bắt đầu chương trình, người học phải khai báo rõ **Mode H (Phần cứng đầy đủ)** hoặc **Mode S (Mô phỏng + Tập dữ liệu thực địa)** (xem Mục 2.4). Mọi báo cáo Lab và kiểm thử nghiệm thu đều phải ghi rõ **Hồ sơ Nền tảng (Platform Profile)** (Mục 2.1) và **Chế độ Thực thi** (`Mode H` hoặc `Mode S`) đã dùng.
- **Khóa phiên bản phần mềm (Version pinning):** Mọi bài Lab phải ghi nhận chính xác phiên bản hệ điều hành, bản phân phối ROS 2, phiên bản Gazebo, bản phát hành Nav2 và kho mã nguồn bên thứ ba (URL, nhánh `branch`, mã `commit hash`).
- **Cam kết ngưỡng nghiệm thu trước kiểm thử:** Các ô giữ chỗ `<TBD>` trong bảng chính sách và nghiệm thu đều đi kèm **Dải giá trị tham chiếu mẫu** (cho robot mặt đất điển hình chạy vận tốc `1.0–1.5 m/s`). Người học bắt buộc thay thế mọi ô `<TBD>` bằng con số cụ thể, có cơ sở tính toán cho robot của mình *trước khi* bấm máy chạy kiểm thử nghiệm thu.
- **Tích lũy từ Lab lên Dự án:** Các Dự án Thực hành Tổng hợp (`P01–P13` tại Mục 6) không phải bài tập tách rời phải viết lại từ đầu; mỗi dự án là bước đóng gói, tái cấu trúc sạch và chuẩn hóa tài liệu từ một nhóm bài Lab đã làm trong học phần tương ứng.

## 0.3 Tiêu chí rà soát cho các phiên bản tiếp theo

Một bản sửa đổi chỉ được chấp nhận khi bảo toàn đầy đủ tính truy vết hai chiều (Mục 8), giữ cho mọi tiêu chí đánh giá học phần đo lường được bằng con số ở cả `Mode H` lẫn `Mode S`, tương thích với các bản ROS 2 LTS đang còn hiệu lực hỗ trợ, và đã được đối chiếu qua minh chứng thực tế của ít nhất một học viên hoàn thành.

---

# 1. Tổng Quan Chương Trình

## 1.1 Mục đích

Chương trình này xây dựng năng lực hiểu sâu và làm chủ thực tế về Định vị và Lập bản đồ đồng thời (SLAM), định vị (localization), hợp nhất cảm biến (sensor fusion) và điều hướng tự hành sử dụng ROS 2 Nav2, áp dụng được cho **bất kỳ lớp robot di động nào**.

Lộ trình được thiết kế cho người kỹ sư muốn vượt qua ngưỡng "chỉ biết chạy các gói có sẵn". Khi hoàn thành chương trình, người học có khả năng:

- Giải thích từ gốc rễ toán học và thuật toán của SLAM, ước lượng trạng thái và điều hướng tự hành.
- Đọc hiểu mã nguồn, gỡ lỗi, chỉnh sửa và tích hợp các phần mềm robotics mã nguồn mở.
- Xây dựng trọn vẹn một dây chuyền (pipeline) lập bản đồ, định vị, lập kế hoạch đường đi và điều khiển chuyển động.
- Lựa chọn đúng thuật toán, mô hình động học và bộ điều khiển khớp với cơ cấu di chuyển và tổ hợp cảm biến của từng loại robot.
- Đánh giá hiệu năng hệ thống bằng các thí nghiệm có tính lặp lại và chỉ tiêu định lượng rõ ràng.
- Vận hành robot cả trong nhà (indoor) lẫn ngoài trời (outdoor), bao gồm dẫn đường GNSS/RTK và xử lý khi tín hiệu định vị suy giảm.
- Thiết kế tính an toàn (safety), độ tin cậy (reliability) và khả năng quan sát chẩn đoán (observability) ngay từ kiến trúc ban đầu.
- Chuyển hóa một bản mẫu thử nghiệm (prototype) chạy được thành một sản phẩm phần mềm robot dễ bảo trì và mở rộng.

## 1.2 Phạm vi

**Trong phạm vi (In scope)**

- Robot di động mặt đất hoạt động trong môi trường 2D hoặc 2.5D: nhà kho, nhà máy, văn phòng, khuôn viên trường/khu đô thị, trang trại, công trường, đường nội bộ ngoài trời.
- Các lớp cơ cấu di chuyển: vi sai hai bánh (differential drive), trượt quay và bánh xích (skid-steer / tracked), dẫn hướng kiểu ô tô (Ackermann), toàn hướng (omnidirectional), và robot có chân (lấy robot bốn chân — quadruped làm mẫu tham chiếu).
- Cảm biến: LiDAR 2D và 3D, camera (đơn mục mono, lập thể stereo, chiều sâu RGB-D), IMU, đo hành trình từ bánh xe / xích / chân, và GNSS/RTK.

**Ngoài phạm vi (Out of scope — có thể bổ sung làm chuyên đề mở rộng)**

- Phương tiện bay (UAV/drone) và phương tiện ngầm dưới nước (AUV/ROV).
- Tay máy di động (mobile manipulation) và lập kế hoạch quỹ đạo cánh tay robot.
- Điều phối đội xe đa robot phức tạp vượt ngoài phạm vi phân tách không gian tên cơ bản (multi-robot namespacing; ví dụ điều phối giao thông với Open-RMF).
- Điều khiển cân bằng toàn thân (whole-body control) và thiết kế dáng đi (gait design) cấp thấp cho robot có chân (chương trình xem bộ điều khiển dáng đi là một phân hệ có sẵn từ nhà sản xuất hoặc được phát triển tách biệt).
- Leo cầu thang hoàn chỉnh trên mọi nền tảng, trừ trường hợp phần cứng của người học đã hỗ trợ chính thức chế độ này.

## 1.3 Yêu cầu kiến thức đầu vào (Prerequisites)

| Lĩnh vực | Mức độ yêu cầu tối thiểu | Tiêu chí miễn giảm để theo lộ trình tăng tốc 32 tuần |
|---|---|---|
| Linux | Sử dụng thoải mái shell, quản lý gói, mạng, phân quyền, `systemd` cơ bản | Làm việc hàng ngày trên Linux CLI + nắm cơ bản Docker |
| C++ | C++14/17: lớp (class), template, con trỏ thông minh, STL, CMake | Đã có dự án C++17 + thư viện Eigen kèm kiểm thử đơn vị (`gtest`) |
| Python | Viết kịch bản xử lý dữ liệu, NumPy, vẽ đồ thị | Thành thạo kịch bản phân tích log bằng NumPy / Matplotlib |
| Toán học | Đại số tuyến tính, giải tích và xác suất thống kê bậc đại học | Nắm vững phân rã SVD, ma trận Jacobi, phân phối chuẩn nhiều chiều |
| ROS 2 | Có trước là lợi thế nhưng chưa bắt buộc; M00 sẽ trang bị từ nền tảng | Đã tự viết node ROS 2, phát/tra cứu cây TF2, viết mô hình URDF |
| Git | Phân nhánh (branch), tạo Pull Request, gắn thẻ phiên bản (tag) | Đã quen với quy trình CI/CD (GitHub Actions / GitLab CI) |

## 1.4 Quỹ thời gian cam kết & các nhịp độ học

- **Lộ trình Làm chủ Tiêu chuẩn (36 tuần):** Giả định đầu tư **15–18 giờ/tuần** (tổng cộng ~540–650 giờ). Phân bổ đủ độ "thở" cho toán nền tảng & C++ Eigen (M00), tích hợp phần cứng & GNSS/RTK (M04), bản đồ địa hình 2.5D (M05) và tối ưu nhúng thực tế (M06).
- **Lộ trình Tăng tốc (32 tuần):** Dành cho kỹ sư đã thỏa mãn tiêu chí đầu vào nâng cao ở Mục 1.3 (rút gọn M00 xuống còn 2 tuần, đồng thời gom gọn M04 và M06 mỗi học phần 1 tuần).
- **Lộ trình Bán thời gian cho người đi làm (55–68 tuần):** Với quỹ thời gian **8–10 giờ/tuần**, người học đi tuần tự hết các nội dung Cốt lõi (Core) và để dành các mục Mở rộng (☆) sau khi hoàn tất Đồ án Capstone.

> [!IMPORTANT]
> Lịch trình theo tuần là khung tham chiếu chứ không phải hạn chót chạy theo hình thức. Tuyệt đối không bỏ qua bước đánh giá định lượng hay kiểm định tính nhất quán của bộ ước lượng chỉ để kịp tiến độ trên lịch.

## 1.5 Triết lý học tập

Chương trình đi qua 5 cấp độ năng lực cho mỗi chủ đề:

1. **Hiểu bản chất (Understand):** Nắm vững mô hình toán học, các giả định ngầm và thuật toán cốt lõi.
2. **Tái hiện (Reproduce):** Chạy các hệ thống tham chiếu chuẩn và tái lập đúng kết quả công bố trên tập dữ liệu công khai.
3. **Tự cài đặt (Implement):** Tự tay viết các phiên bản rút gọn nhưng chuẩn xác của những thuật toán và thành phần trọng yếu.
4. **Tích hợp (Integrate):** Kết nối đồng bộ cảm biến, định vị, lập kế hoạch, điều khiển quỹ đạo và giao diện cơ cấu chấp hành của robot.
5. **Tối ưu hóa (Optimize):** Đo đạc hiệu năng thực, vạch trần các chế độ lỗi (failure modes) và gia cố độ tin cậy hệ thống.

Hai nguyên tắc kỹ nghệ bất di bất dịch xuyên suốt toàn khóa:

- **Cấu hình được không đồng nghĩa với hiểu bản chất (*Configuration is not understanding*).** Không bao giờ coi việc sửa file YAML cho robot chạy được là đã nắm được nguyên lý và giới hạn của hệ thống.
- **Đo lường bằng con số, không phán đoán bằng mắt (*Measure, don't eyeball*).** Một bản đồ "trông có vẻ nét trên RViz" hay một robot "trông chạy khá mượt" không có giá trị chứng minh kỹ thuật. Mọi nhận định đều phải đi kèm chỉ số (metric), phương pháp đo, tập dữ liệu và thống kê qua nhiều lần chạy.

## 1.6 Chuẩn đầu ra mục tiêu

Đồ án tốt nghiệp (Capstone) là một hệ thống robot tự hành hoàn chỉnh trên lớp nền tảng do người học chọn, có khả năng:

- Xây dựng, lưu trữ, quản lý phiên bản và tái sử dụng bản đồ.
- Định vị bằng tổ hợp cảm biến bổ trợ lẫn nhau và báo cáo độ tin cậy định vị theo thời gian thực.
- Điều hướng tự hành trong nhà bằng ROS 2 Nav2 (sử dụng luồng lệnh `TwistStamped` có gắn nhãn thời gian).
- Điều hướng theo lộ trình ngoài trời kết hợp GNSS/RTK và nhận thức vật cản cục bộ.
- Chuyển tiếp mượt mà giữa môi trường trong nhà và ngoài trời mà không làm đứt gãy hay nhảy đột ngột tư thế robot.
- Tiếp tục vận hành an toàn khi chất lượng RTK suy giảm từ `Fixed` xuống `Float`, `Differential/Standalone` hoặc mất sóng hoàn toàn, tuân theo chính sách định sẵn và ngân sách trôi (Drift Budget) đã chứng minh.
- Phát hiện cả chướng ngại dương và chướng ngại âm (hố, bậc thềm sụt), đánh giá khả năng vượt địa hình phù hợp với cơ cấu di chuyển của robot.
- Chuyển đổi lệnh điều hướng thành lệnh điều khiển hợp lệ cho giao diện cơ cấu chấp hành trong giới hạn động học và động lực học.
- Chuyển về trạng thái an toàn (safe state) khi xảy ra các lỗi xác định, có tầng bảo vệ độc lập với phần mềm điều hướng.
- Báo cáo trạng thái nhiệm vụ, tư thế, chất lượng định vị và mã lỗi lên ứng dụng Trung tâm Điều hành Nhiệm vụ (Mission Control).

---

# 2. Hồ Sơ Nền Tảng Robot & Chế Độ Thực Thi

Chương trình được thiết kế độc lập với phần cứng cụ thể. Ngay từ tuần đầu, mỗi người học chọn một **Hồ sơ Nền tảng chính (Primary Platform Profile)** và một **Chế độ Thực thi (Execution Mode)** (kèm một hồ sơ nền tảng phụ trong mô phỏng để kiểm chứng tính đa nền tảng ở M07). Các bài Lab gắn nhãn **[P]** bắt buộc thực hiện trên Hồ sơ Nền tảng chính của người học.

## 2.1 Năm lớp cơ cấu di chuyển (Locomotion classes)

| Mã hồ sơ | Lớp cơ cấu di chuyển | Lệnh chuyển động điển hình | Ràng buộc động học | Nguồn đo hành trình (Odometry) chính | Chế độ lỗi (Failure modes) đặc trưng |
|---|---|---|---|---|---|
| **P-DD** | Vi sai hai bánh (Differential drive) | `vx, wz` | Phi toàn hướng (non-holonomic); xoay tại chỗ được | Encoder bánh xe + IMU | Trượt bánh trên sàn nhẵn/ướt, giật bánh tự lựa (caster), sai số tỷ lệ bán kính và khoảng cách hai bánh |
| **P-SS** | Trượt quay / Bánh xích (Skid-steer / tracked) | `vx, wz` | Phi toàn hướng; khi quay gây trượt ngang rất lớn; lực cản quay phụ thuộc mặt đất | Encoder xích/bánh + IMU (góc yaw từ encoder hầu như không đáng tin) | Sai số góc hướng (yaw) cực lớn khi vào cua, tâm quay tức thời (ICR) dịch chuyển theo địa hình, rung chấn khung gầm mạnh |
| **P-AK** | Kiểu ô tô (Ackermann) | `v, steering_angle` (hoặc `vx, wz` kèm bán kính quay tối thiểu) | Có bán kính quay vòng tối thiểu; **không** xoay tại chỗ được; có thể bị hạn chế lùi | Encoder bánh xe + cảm biến góc lái + IMU | Không tìm được quỹ đạo khả thi sát vật cản/góc hẹp, phải quay đầu nhiều đỏ, trôi điểm 0 góc lái |
| **P-OM** | Toàn hướng (Omnidirectional — bánh mecanum / omni) | `vx, vy, wz` | Toàn hướng (holonomic); chuyển động ngang thường kém chính xác và ít bám hơn tiến/lùi | Encoder 4 bánh + IMU | Trượt con lăn phụ, rất nhạy với khe rãnh/sàn gồ ghề, trôi ngang khi mang tải lệch |
| **P-LG** | Robot có chân (Legged — tham chiếu robot 4 chân) | `vx, vy, wz` (+ tư thế thân, chế độ dáng đi) qua API hãng | Tương đương toàn hướng trên mặt phẳng; giới hạn tốc độ phụ thuộc dáng đi & địa hình; thân dao động theo từng bước | Động học chân + ước lượng tiếp xúc bàn chân + IMU (từ SDK hãng hoặc tự ước lượng) | Trượt chân trên nền trơn/đất rời, độ trôi thay đổi theo dáng đi (walk/trot), rung lắc cảm biến và dao động chúi/nghiêng (pitch/roll) làm lệch tầm nhìn |

## 2.2 Bản đặc tả Hồ sơ Nền tảng (Profile definition sheet)

Vào đầu học phần M00, người học lập một tài liệu đặc tả ngắn gọn dài 1 trang (`platform/profile-sheet.md` kèm file cấu hình máy đọc được `platform/profile.yaml`) gồm 8 mục:

1. **Cơ cấu & Giao diện lệnh:** Lớp cơ cấu di chuyển, Chế độ Thực thi (`Mode H` hoặc `Mode S`), giao diện nhận lệnh (topic/API, `TwistStamped` hay `Twist`, đơn vị đo, tần số gửi, hành vi khi quá thời gian chờ watchdog).
2. **Giới hạn động học & động lực học:** Vận tốc tiến/lùi/ngang/góc cực đại, gia tốc tăng tốc và gia tốc phanh cực đại, bán kính quay tối thiểu, độ dốc tối đa, chiều cao bậc thềm và bề rộng khe rãnh tối đa vượt được.
3. **Hình học thân xe:** Đa giác đường bao (`footprint` tĩnh và biến thiên động nếu có), khoảng sáng gầm, chiều cao và góc nghiêng gá đặt từng cảm biến.
4. **Tổ hợp cảm biến & Vùng mù:** Mã hiệu cảm biến, tần số quét, cơ chế đồng bộ thời gian, trường nhìn (FOV) và các vùng mù hình học do chính thân robot che khuất (đặc biệt là khoảng cách giao cắt mặt đất gần nhất để nhìn thấy chướng ngại âm).
5. **Đặc tính sai số Odometry:** Các nguồn đo hành trình hiện có và đặc trưng sai số hệ thống / ngẫu nhiên dự kiến.
6. **Ngân sách tính toán & Năng lượng:** Máy tính nhúng mục tiêu (VD: Jetson Orin NX / x86 NUC), trần tài nguyên CPU/GPU/RAM, giới hạn tản nhiệt và công suất cấp nguồn cho cảm biến.
7. **Kiến trúc An toàn:** Mạch dừng khẩn cấp phần cứng (Hardware E-stop), cảm biến laser an toàn hoặc cản va cơ khí (bumper), cơ chế dừng bảo vệ của hãng sản xuất và trạng thái nghỉ an toàn mặc định.
8. **Miền thiết kế vận hành (ODD):** Môi trường trong nhà / ngoài trời, loại bề mặt sàn/đường, điều kiện ánh sáng, giới hạn mưa/bụi và mức độ thông thoáng bầu trời cho GNSS.

## 2.3 Các quyết định kỹ thuật phụ thuộc nền tảng trong chương trình

| Quyết định thiết kế | Học phần giải quyết |
|---|---|
| Mô hình động học Odometry, hiệu chuẩn và ma trận hiệp phương sai phụ thuộc trạng thái | M00, M04 |
| Vị trí gá đặt cảm biến, hiệu chuẩn ngoại, lọc tự thân (self-filtering) và khử méo chuyển động | M02, T2 |
| Bộ lập kế hoạch toàn cục và mô hình động học (2D, Hybrid-A*, State Lattice) | M03 |
| Bộ điều khiển quỹ đạo cục bộ và mô hình chuyển động (DiffDrive, Omni, Ackermann) | M03 |
| Đa giác đường bao (footprint), hàm suy giảm vùng đệm (inflation) và khoảng cách an toàn tối thiểu | M03 |
| Chính sách đánh giá khả năng vượt địa hình & phát hiện chướng ngại âm | M05 |
| Bộ chuyển đổi lệnh chuyển động (Motion Command Adapter), chuyển chế độ và giới hạn watchdog | M03, M05 |
| Quãng đường phanh thực nghiệm và kích thước các vùng bảo vệ an toàn | T1, M03, M05 |

## 2.4 Hai Chế độ Thực thi: Mode H (Phần cứng đầy đủ) vs. Mode S (Mô phỏng + Dữ liệu thực địa)

Không phải kỹ sư tự học độc lập nào cũng sẵn có ngay bãi thử nghiệm ngoài trời, bộ thu RTK hai anten và hệ thống đo chuẩn độc lập (Total Station / trạm RTK đối chiếu thứ hai). Để giữ nguyên tính khắt khe kỹ thuật mà không tạo rào cản thiết bị bất khả thi, phiên bản v1.2 quy định hai chế độ thực thi chính thức:

| Khía cạnh | Mode H — Nhánh Phần cứng Đầy đủ (Phòng R&D / Nhóm có Robot thực) | Mode S — Nhánh Mô phỏng + Tập dữ liệu Thực địa (Kỹ sư Tự học Độc lập) |
|---|---|---|
| **Robot & Cơ cấu chấp hành** | Robot di động vật lý + bản sao số (digital twin) trên Gazebo | Mô hình Gazebo Harmonic sát thực tế vật lý của Hồ sơ Nền tảng + tiến trình giả lập phần cứng HIL cho Motion Command Adapter |
| **Dữ liệu SLAM & LIO (M02)** | Tập dữ liệu công khai + dữ liệu rosbag tự thu trên robot thật | Tập dữ liệu thô đa cảm biến công khai khớp loại cảm biến/chuyển động (VD: Newer College, Hilti, M2DGR, MulRan, BotanicGarden) |
| **GNSS/RTK & Mất sóng (M04–M05)** | Bộ thu GNSS/RTK thật + ngắt/làm suy giảm luồng NTRIP thực tế | Cảm biến NavSat trên Gazebo gắn plugin nhiễu đa đường / mất sóng + rosbag thực địa ngoài trời có sẵn RTK+LIO (VD: M2DGR / UrbanNav) |
| **Dữ liệu chuẩn — Ground Truth (T3)** | Hệ thống bắt chuyển động MoCap / Máy toàn đạc (Total Station) / Mốc đo đạc / Bộ RTK độc lập thứ hai | Tư thế chuẩn tuyệt đối từ trình mô phỏng (`gz`) + quỹ đạo chuẩn cỡ milimet đi kèm các tập dữ liệu công khai (Leica TLS / MoCap / RTK-INS) |
| **Ngân sách tính toán (T2)** | Đo trực tiếp trên máy tính nhúng mục tiêu (VD: Jetson Orin) kèm bài test ngâm nhiệt (thermal soak) | Đo trong container Docker khóa cứng giới hạn tài nguyên (`--cpus`, `--memory`) kèm hệ số quy đổi CPU; bài test nhiệt ghi chú *Chờ phần cứng thực* |
| **Nghiệm thu An toàn (T1)** | Đo quãng đường phanh vật lý trên sàn + đo độ trễ ngắt mạch E-stop phần cứng | Đo độ trễ watchdog phần mềm & `CollisionMonitor`; thiết kế sơ đồ nguyên lý mạch E-stop độc lập và gắn nhãn *Chỉ mới kiểm chứng mô phỏng* |

> [!WARNING]
> Người học theo nhánh **Mode S** tuyệt đối **không** được tuyên bố hệ thống đã đạt chứng nhận an toàn phần cứng hay quãng đường phanh thực địa. Mọi báo cáo đồ án Mode S bắt buộc gắn nhãn minh bạch `SIM-AND-DATASET-VERIFIED / HARDWARE-UNVERIFIED` tại các bài kiểm thử an toàn vật lý (`CAP-015`, bài test nhiệt `CAP-017`).

---

# 3. Cấu Trúc Chương Trình

## 3.1 Danh mục Học phần (Kế hoạch chuẩn 36 tuần)

| Học phần | Chủ đề | Thời lượng chuẩn | Tuần (36w) | Lộ trình tăng tốc (32w) |
|---|---|---:|---|---|
| **M00** | Toán học, Cơ sở Robotics và Nền tảng ROS 2 | 4 tuần | 1–4 | 2 tuần (1–2) |
| **M01** | Toán học cho SLAM và Ước lượng Trạng thái | 4 tuần | 5–8 | 4 tuần (3–6) |
| **M02** | LiDAR SLAM, Visual SLAM và LiDAR-Inertial Odometry (LIO) | 5 tuần | 9–13 | 5 tuần (7–11) |
| **M03** | Kiến trúc ROS 2 Nav2 và Thích nghi Nền tảng Robot | 5 tuần | 14–18 | 5 tuần (12–16) |
| **M04** | Định vị, Hợp nhất Cảm biến và GNSS/RTK | 5 tuần | 19–23 | 4 tuần (17–20) |
| **M05** | Điều hướng Nâng cao: Địa hình 2.5D, Ngoài trời và Quản lý Nhiệm vụ | 5 tuần | 24–28 | 5 tuần (21–25) |
| **M06** | Tích hợp Hệ thống, Hiệu năng Thời gian thực và Độ tin cậy | 5 tuần | 29–33 | 4 tuần (26–29) |
| **M07** | Phát triển Sản phẩm Robot Tự hành Đa nền tảng | 3 tuần | 34–36 | 3 tuần (30–32) |
| **Tổng cộng** | | **36 tuần** | **1–36** | **32 tuần** |

## 3.2 Các mạch kỹ thuật xuyên suốt (Cross-cutting tracks)

Các mạch này chạy song hành cùng các học phần thay vì dồn xuống cuối khóa. Cuối mỗi học phần đều quy định rõ hạng mục bàn giao của từng mạch.

| Mã mạch | Tên mạch kỹ thuật | Thời gian chạy (36w) | Mục tiêu cốt lõi |
|---|---|---|---|
| **T1** | Kỹ thuật An toàn (Safety Engineering) | Tuần 1–36 | Sổ đăng ký mối nguy (Hazard Log), FMEA/STPA, vật lý quãng đường phanh, E-stop độc lập, Hồ sơ an toàn |
| **T2** | Khởi tạo Phần cứng & Ngân sách Tính toán | Tuần 5–33 | Trình điều khiển cảm biến, đồng bộ thời gian, định mức CPU/GPU/RAM/Nhiệt độ |
| **T3** | Đánh giá Định lượng, Tập dữ liệu & Ground Truth | Tuần 9–36 | Công cụ `evo`, CloudCompare, quy trình lấy dữ liệu chuẩn, báo cáo thống kê đa lượt chạy |
| **T4** | Các Cột mốc Đồ án (`CM0`–`CM8`) | Tuần 1–36 | Tích hợp cuốn chiếu hệ thống Capstone ngay từ tuần thứ nhất |

## 3.3 Toàn cảnh lộ trình học tập

```mermaid
flowchart LR
    M00["M00 Nền tảng<br/>(T1–4)"] --> M01["M01 Toán Ước lượng<br/>(T5–8)"]
    M01 --> M02["M02 SLAM & LIO<br/>(T9–13)"]
    M02 --> M03["M03 Nav2 & Adapter<br/>(T14–18)"]
    M03 --> M04["M04 Hợp nhất & RTK<br/>(T19–23)"]
    M04 --> M05["M05 Địa hình & Nhiệm vụ<br/>(T24–28)"]
    M05 --> M06["M06 Tích hợp & CI<br/>(T29–33)"]
    M06 --> M07["M07 Sản phẩm & API<br/>(T34–36)"]

    subgraph Tracks["Các Mạch Kỹ Thuật Xuyên Suốt"]
        direction TB
        T1["T1: Kỹ thuật An toàn & Sổ Mối nguy (Tuần 1–36)"]
        T2["T2: Khởi tạo Phần cứng & Ngân sách Tính toán (Tuần 5–33)"]
        T3["T3: Đánh giá Định lượng, Dữ liệu & Ground Truth (Tuần 9–36)"]
        T4["T4: Cột mốc Đồ án Tích hợp Cuốn chiếu CM0 → CM8 (Tuần 1–36)"]
    end
```

---

# 4. Nội Dung Chi Tiết Từng Học Phần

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

---

## M01 — Toán Học Cho SLAM và Ước Lượng Trạng Thái

**Thời lượng:** 4 tuần

### Mục tiêu học tập

- Phát biểu chặt chẽ bài toán Online SLAM và Full SLAM dưới góc độ xác suất và tối ưu hóa phi tuyến.
- So sánh phương pháp lọc Bayes (filtering) và làm trơn đồ thị nhân tử (factor-graph smoothing), nắm rõ các giả định về tính quan sát được (observability) và tuyến tính hóa.
- Thực hiện ước lượng trạng thái và lan truyền hiệp phương sai chuẩn xác trên đa tạp `SO(3)` và `SE(3)`.
- Nắm vững bộ máy toán học đứng sau các hệ thống LIO/VIO hiện đại (ESKF, IEKF, tiền tích phân IMU, tối ưu đồ thị tư thế).
- Kiểm định định lượng tính nhất quán thống kê của bộ ước lượng bằng ngưỡng $\chi^2$ của chỉ số NEES và NIS.

### Chủ đề chi tiết

#### 1.1 Phát biểu bài toán SLAM

- Trạng thái quỹ đạo robot và bản đồ/điểm mốc dưới dạng các biến ngẫu nhiên đồng thời.
- Mô hình chuyển động sinh dữ liệu và mô hình quan sát cảm biến.
- Online SLAM (lọc phân phối hậu nghiệm biên tại thời điểm hiện tại) so với Full SLAM (làm trơn toàn bộ quỹ đạo).
- Phân tích tính quan sát được: các bậc tự do toàn cục không quan sát được (VD: vị trí 3D toàn cục và góc yaw quanh trục trọng trường khi chỉ có IMU + cảm biến tương đối) và tự do chọn gốc quy chiếu (gauge freedom).
- Sự nhập nhằng trong liên kết dữ liệu (data association) và hiện tượng trùng lặp nhận thức (perceptual aliasing).

#### 1.2 Lọc Bayes

- Bộ lọc Bayes đệ quy: bước dự đoán (Chapman-Kolmogorov) và bước cập nhật đo lường.
- Bộ lọc Kalman tuyến tính (KF) và Bộ lọc Kalman Mở rộng (EKF).
- **Bộ lọc Kalman Trạng thái Sai số (ESKF):** tách tích phân trạng thái danh định (nominal state) khỏi ước lượng trạng thái sai số nhỏ (error state), phép đặt lại ma trận Jacobi sau khi tiêm sai số, và lý do ESKF tránh được suy biến tham số hóa trên hệ thống dẫn động bằng IMU.
- **Bộ lọc EKF Lặp (IEKF):** sự tương đương với bước tối ưu Gauss-Newton trong pha cập nhật đo lường và lý do họ thuật toán FAST-LIO2 đạt độ chính xác cao với sai số điểm-đến-mặt phẳng kết hợp chặt.
- Bộ lọc Kalman Unscented (UKF) và phép biến đổi điểm sigma.
- Bộ lọc hạt (Particle Filter) và lấy mẫu lại theo trọng số quan trọng tuần tự (MCL / AMCL).
- Cổng lọc thống kê (Statistical gating): khoảng cách Mahalanobis và kiểm định giả thuyết $\chi^2$ (chi-squared).

#### 1.3 Ước lượng trên manifold

- Nhóm Lie `SO(3)`, `SE(3)` và đại số Lie tương ứng $\mathfrak{so}(3)$, $\mathfrak{se}(3)$.
- Quy ước nhiễu trái (left perturbation) so với nhiễu phải (right perturbation), ma trận liên hợp (Adjoint) và Jacobian phải/trái.
- Phép co rút (Retraction) và hình thức hóa toán tử $\boxplus$ / $\boxminus$ ("boxplus / boxminus" theo Hertzberg và cộng sự / thư viện `Sophus` / `manif`).
- Biểu diễn ma trận hiệp phương sai trên không gian tiếp tuyến.

#### 1.4 Factor graph và bình phương tối thiểu phi tuyến

- Suy diễn MAP quy về bài toán bình phương tối thiểu phi tuyến trên đồ thị hai phía (bipartite factor graph).
- Thuật toán Gauss-Newton, Levenberg-Marquardt và miền tin cậy Dogleg.
- Cấu trúc thưa của ma trận Jacobi và ma trận Thông tin (Hessian); phần bù Schur (Schur complement) và thứ tự khử biến (COLAMD / nested dissection).
- Làm trơn tăng trưởng và cây Bayes (nguyên lý iSAM2).
- Biên hóa cửa sổ trượt (sliding-window marginalization), hiện tượng lấp đầy ma trận thưa (fill-in), và kỹ thuật First-Estimates Jacobians (FEJ) để ngăn lỗi tự sinh thông tin giả trên hướng không quan sát được.
- Hàm mất mát bền vững / M-estimators (nhân Huber, Cauchy, Geman-McClure, Dynamic Covariance Scaling) để triệt tiêu ngoại lai.

#### 1.5 Mô hình IMU và preintegration

- Mô hình đo lường con quay hồi chuyển và gia tốc kế MEMS: mật độ nhiễu trắng, bước đi ngẫu nhiên của độ lệch (bias random walk), sai số tỷ lệ và ảnh hưởng của véc-tơ trọng trường.
- Phân tích phương sai Allan (đọc thông số datasheet so với thực nghiệm thu log tĩnh).
- Tiền tích phân IMU trên đa tạp (Forster và cộng sự): nén hàng trăm mẫu IMU giữa hai khung khóa (keyframes) thành một nhân tử chuyển động tương đối duy nhất kèm đạo hàm bậc nhất theo bias để không phải tích phân lại khi ước lượng bias thay đổi.

#### 1.6 SLAM dựa trên đồ thị

- Đồ thị tư thế (Pose graph): các đỉnh khung khóa, ràng buộc odometry nối tiếp và ràng buộc đóng vòng (loop closure).
- Hậu quả phá hủy bản đồ của việc nhận nhầm đóng vòng (false-positive loop closure) và chiến lược bảo vệ tầng tối ưu phía sau (nhân bền vững, kiểm tra tính nhất quán cặp đôi).

#### 1.7 Scan matching

- ICP điểm-đến-điểm (Point-to-Point), điểm-đến-mặt phẳng (Point-to-Plane) và ICP Tổng quát hóa (GICP — phân phối-đến-phân phối).
- Biến đổi Phân phối Chuẩn (NDT — Normal Distributions Transform).
- Đối sánh quét tương quan đa phân giải 2D (dùng trong SLAM Toolbox / Cartographer).
- Cấu trúc tăng tốc truy vấn không gian: cây KD-tree, cây KD tăng trưởng (`ikd-Tree`) và bảng băm voxel (spatial voxel hashing).
- Cực tiểu địa phương và suy biến hình học (hành lang dài nhẵn, bãi trống phẳng, đường hầm đồng nhất): phân tích phổ trị riêng của ma trận Hessian đăng ký $J^\top J$.

#### 1.8 Biểu diễn bản đồ

- Lưới chiếm chỗ 2D (Occupancy grid) và mô hình cảm biến ngược dưới dạng tỷ số log-odds.
- Bản đồ con đám mây điểm 3D (point-cloud submaps) và phần tử bề mặt (surfels).
- Bản đồ độ cao 2.5D (Elevation / Grid maps).
- Biểu diễn thể tích 3D: OctoMap, Trường khoảng cách có dấu cắt cụt (TSDF) và Trường khoảng cách có dấu Euclid (ESDF — dùng trong `nvblox` / `voxblox`).

#### 1.9 Tính nhất quán của bộ ước lượng

- Bình phương Sai số Ước lượng Chuẩn hóa (**NEES** — cần dữ liệu chuẩn ground truth) và Bình phương Đổi mới Chuẩn hóa (**NIS** — giám sát trực tuyến được).
- Khoảng tin cậy $\chi^2$ hai phía qua nhiều lượt mô phỏng Monte Carlo.
- Chẩn đoán bộ lọc quá tự tin ("overconfident / smug" — ước lượng phương sai nhỏ hơn sai số thật) so với quá dè dặt (underconfident), và hiểu vì sao quá tự tin làm hỏng hoàn toàn khâu hợp nhất cảm biến và cổng loại bỏ ngoại lai.

### Bài thực hành Lab

- **LAB-01-01:** Cài đặt bộ lập bản đồ lưới chiếm chỗ 2D dùng thuật toán dò tia Bresenham và kẹp ngưỡng log-odds *(tích lũy vào Dự án P03)*.
- **LAB-01-02:** Cài đặt bộ lọc hạt 2D (MCL) với mô hình quan sát trường hợp lý (likelihood field) và lấy mẫu lại thích nghi *(tích lũy vào Dự án P03)*.
- **LAB-01-03:** Cài đặt bộ lọc ESKF trên đa tạp (dùng `Sophus`, `manif`, hoặc hàm `SO(3)` tự viết) hợp nhất IMU 6 trục tổng hợp + đo lường vị trí 3D có nhiễu; vẽ đồ thị Monte Carlo NEES và NIS kèm ngưỡng tin cậy 95% $\chi^2$ và minh họa một trường hợp bộ lọc bị quá tự tin *(tích lũy vào Dự án P03)*.
- **LAB-01-04:** Tự cài đặt ICP điểm-đến-điểm và điểm-đến-mặt phẳng bằng C++; đo miền hội tụ và khảo sát trị riêng nhỏ nhất của ma trận $J^\top J$ trong đám mây điểm hành lang suy biến *(tích lũy vào Dự án P04)*.
- **LAB-01-05:** Xây dựng và tối ưu đồ thị tư thế 2D/3D bằng Ceres Solver hoặc GTSAM; tiêm 2 ràng buộc đóng vòng sai và định lượng độ phục hồi quỹ đạo khi có và không có hàm mất mát bền vững Cauchy/Huber *(tích lũy vào Dự án P03)*.
- **LAB-01-06:** So sánh độ trôi odometry vòng hở với độ chính xác quỹ đạo sau đóng vòng bằng chỉ số Sai số Quỹ đạo Tuyệt đối (ATE) *(tích lũy vào Dự án P03)*.
- **LAB-01-07 ☆:** Cài đặt tiền tích phân IMU trên đa tạp có hiệu chỉnh đạo hàm theo bias và kiểm chứng khớp với tích phân từng bước.

### Sản phẩm bàn giao

- Báo cáo kỹ thuật so sánh kiến trúc LIO dùng IEKF và LIO dùng đồ thị nhân tử cùng các chế độ mất tính nhất quán của chúng.
- Hoàn thành Dự án **P03** (Bộ công cụ Ước lượng Trạng thái & Đồ thị Tư thế kèm kiểm định NEES/NIS) và phần 1 của Dự án **P04** (Đối sánh Đám mây điểm).

### Hoạt động theo Mạch xuyên suốt

- **T4:** Hoàn thành cột mốc đồ án **CM1**.

### Đánh giá học phần

Người học phải giải thích chặt chẽ bằng toán học và hình học vì sao một hệ thống SLAM có thể vẽ ra bản đồ cục bộ trông rất sắc nét nhưng vẫn bị cong vênh kích thước toàn cục hoặc âm thầm rơi vào trạng thái quá tự tin hiệp phương sai, đồng thời trình diễn cách dùng NEES/NIS và trị riêng Hessian để vạch trần lỗi đó.

---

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

---

## M03 — Kiến Trúc ROS 2 Nav2 và Thích Nghi Nền Tảng Robot

**Thời lượng:** 5 tuần

### Mục tiêu học tập

- Làm chủ kiến trúc các máy chủ vòng đời (lifecycle servers) của ROS 2 Nav2, giao diện action/topic nội bộ và luồng lệnh vận tốc `TwistStamped`.
- Cấu hình, đo hiệu năng và gỡ lỗi bản đồ chi phí đa tầng (2D / Voxel), đa giác đường bao (`footprint`) và các bộ lọc bản đồ chi phí (costmap filters).
- Lựa chọn và khớp nối toán học giữa bộ lập kế hoạch toàn cục, bộ làm trơn đường đi, bộ điều khiển quỹ đạo cục bộ và hành vi phục hồi phù hợp với cơ cấu di chuyển của robot.
- Tùy biến logic điều phối điều hướng thông qua cây hành vi `BehaviorTree.CPP` XML và tự viết plugin BT bằng C++.
- Thiết kế và kiểm chứng **Bộ chuyển đổi Lệnh chuyển động (Motion Command Adapter)** tách biệt rõ Nav2 với API phần cứng của robot kèm cơ chế bảo vệ watchdog nghiêm ngặt.

### Chủ đề chi tiết

#### 3.1 Kiến trúc Nav2

- Kiến trúc máy chủ được quản lý: `BT Navigator`, `Planner Server`, `Controller Server`, `Smoother Server`, `Behavior Server`, `Waypoint Follower`, `Route Server` (ra mắt chính thức ở Kilted; trên Jazzy kiểm tra gói có sẵn trước khi dùng), `Velocity Smoother`, `Collision Monitor`, và `Opennav Docking Server`.
- Chuyển trạng thái `LifecycleNode` (`Unconfigured` → `Inactive` → `Active` → `Finalized`) và giám sát nhịp tim (bond heartbeat) của `nav2_lifecycle_manager`.
- Vòng đời của `Map Server`, `Costmap 2D` và kỹ thuật gom chung tiến trình bằng `ComposableNodeContainer`.
- Những điểm cốt lõi khi chuyển từ ROS 2 Humble lên Jazzy: Nav2 có tham số **`enable_stamped_cmd_vel`** để dùng `geometry_msgs/TwistStamped` (trên Jazzy mặc định vẫn là `false`, phải bật ở **mọi** node phát/nhận lệnh vận tốc; từ Kilted mặc định là `true`), Behavior Tree dùng `BehaviorTree.CPP` v4 (Humble dùng v3), và thay Gazebo Classic (đã hết vòng đời) bằng **Gazebo Harmonic (`ros_gz`)**. Xác minh tên tham số theo migration guide của đúng bản đã cài.

#### 3.2 Costmap

- Kiến trúc xếp lớp: `Static Layer` (tĩnh), `Obstacle Layer` (vật cản 2D), `Voxel Layer` (đánh dấu/xóa vật cản 3D), `Spatio-Temporal Voxel Layer` (`STVL` — suy giảm theo thời gian), và `Inflation Layer` (tinh chỉnh hệ số suy giảm hàm mũ theo bán kính nội tiếp / ngoại tiếp robot).
- Bộ lọc bản đồ chi phí (Costmap Filters): Vùng cấm đi (`Keepout Zones`), Vùng giới hạn tốc độ (`Speed-Limit Zones`) và Bộ lọc nhị phân.
- Đa giác đường bao thực (`footprint` polygon) so với xấp xỉ hình tròn; cập nhật footprint động (khi gắp/chở hàng hoặc khi robot 4 chân đổi tư thế đứng).
- Bẫy không xóa được vật cản động khi dò tia (raytracing clearing pitfalls — tia trả về giá trị cực đại/vô cùng không xóa được ô vật cản cũ nếu cấu hình sai `inf_is_valid` hoặc ngưỡng kẹp tầm xa).
- Tần số cập nhật và xuất bản của bản đồ chi phí cục bộ trượt theo xe (rolling local costmap) so với bản đồ toàn cục.
- Giao diện `pluginlib` để viết plugin `nav2_costmap_2d::Layer` tùy chỉnh bằng C++ (làm quen tại đây, mở rộng cho địa hình 2.5D ở M05).

#### 3.3 Lập kế hoạch toàn cục

- Tìm kiếm trên lưới phẳng: `NavFn` (Dijkstra / A*) và `SmacPlanner2D`.
- Tìm kiếm tôn trọng ràng buộc động học: **`SmacPlannerHybrid`** (Hybrid-A* trong không gian `SE(2)` với nguyên mẫu chuyển động chỉ tiến Dubins hoặc tiến+lùi Reeds-Shepp) và **`SmacPlannerLattice`** (State Lattice với tập nguyên mẫu điều khiển tùy biến cho Ackermann, Vi sai hoặc Toàn hướng).
- Tìm đường mọi góc độ trên lưới: `ThetaStarPlanner`.
- Làm trơn quỹ đạo hậu xử lý qua `SmootherServer` (Constrained Smoother, Savitzky-Golay, Simple Smoother) mà không vi phạm bán kính quay tối thiểu hay lấn vào vùng an toàn quanh vật cản.

#### 3.4 Điều khiển cục bộ

- **Bộ điều khiển MPPI (`nav2_mppi_controller`):** điều khiển dự báo dựa trên lấy mẫu ngẫu nhiên có hướng dẫn, tinh chỉnh trọng số các hàm chấm điểm (critics), cân đối độ dài chân trời dự báo / kích thước lô mẫu theo tải CPU, và các mô hình động học tích hợp sẵn (`DiffDrive`, `Omni`, `Ackermann`).
- **Regulated Pure Pursuit (`RPP`):** tự động giảm vận tốc dài theo độ cong đường đi và độ gần vật cản, hỗ trợ chạy lùi và nhìn trước kiểm tra va chạm.
- **Bộ điều khiển DWB:** sinh quỹ đạo trong cửa sổ vận tốc động và chấm điểm đa tiêu chí (đặt cạnh MPPI để so sánh).
- **Rotation Shim Controller:** lớp bọc giúp robot phi toàn hướng xoay mũi về hướng đường đi mới trước khi giao cho bộ điều khiển chính (hữu ích cho `P-DD`, **tuyệt đối cấm** dùng cho `P-AK`).
- `VelocitySmoother` (giới hạn gia tốc/độ giật), `GoalChecker` (kiểm tra đích dừng hẳn so với qua điểm) và `ProgressChecker` (tránh báo kẹt giả khi xe xích `P-SS` quay trượt hoặc robot chân `P-LG` bò chậm qua địa hình xấu).

#### 3.5 Ghép Nav2 với nền tảng

| Hồ sơ | Bộ lập kế hoạch toàn cục khuyên dùng (Điểm xuất phát) | Bộ điều khiển cục bộ khuyên dùng (Điểm xuất phát) | Lưu ý tinh chỉnh sống còn theo từng nền tảng |
|---|---|---|---|
| **P-DD** | `SmacPlanner2D` hoặc `ThetaStar`; dùng `SmacPlannerHybrid` nếu cần hướng tiếp cận đích mượt | `MPPI (DiffDrive)` hoặc `RPP` (kèm `RotationShim`) | Cho phép xoay tại chỗ; giới hạn gia tốc góc hợp lý để bánh tự lựa (caster) không bị quật ngang |
| **P-SS** | `SmacPlannerHybrid` (Reeds-Shepp) hoặc `SmacPlanner2D` + bộ làm trơn; phạt nặng góc gắt | `MPPI (DiffDrive)` phạt nặng vận tốc góc, hoặc `RPP` khóa trần `wz` thấp | Hạn chế tối đa xoay tại chỗ trên nền nhám; nới rộng dung sai `ProgressChecker` khi quay do trượt xích |
| **P-AK** | **`SmacPlannerHybrid`** (Dubins/Reeds-Shepp) hoặc **`SmacPlannerLattice`** đặt đúng `minimum_turning_radius` thực | **`MPPI (Ackermann)`** hoặc `RPP` (`use_rotate_to_heading: false`) | **Tuyệt đối cấm** hành vi phục hồi `Spin` và `RotationShim`; dùng đúng đa giác footprint với `base_link` đặt tại tâm cầu sau |
| **P-OM** | `SmacPlanner2D`, `ThetaStar`, hoặc `SmacPlannerLattice` (bộ nguyên mẫu omni) | **`MPPI (Omni)`** hoặc `DWB` (chế độ holonomic) | Giới hạn `vy_max < vx_max` theo độ bám thực của con lăn; phạt chuyển động bò ngang dài nếu odometry ngang dễ trôi |
| **P-LG** | `SmacPlanner2D` hoặc `SmacPlannerLattice` (omni) chạy trên costmap nhận thức địa hình (M05) | **`MPPI (Omni)`** với giới hạn `vx, vy, wz` thay đổi theo dáng đi | Cấm đảo chiều vận tốc đột ngột; khóa trần `vy` thấp hơn `vx`; đồng bộ giới hạn gia tốc với bộ điều khiển dáng đi của hãng |

> [!NOTE]
> Bảng 3.5 là giả thuyết kỹ thuật khởi đầu, không phải đáp án chép sẵn. Bài `LAB-03-05` yêu cầu người học chạy thực nghiệm đối chứng A/B trên bộ kịch bản cố định để bảo vệ lựa chọn cuối cùng bằng số liệu đo.

#### 3.6 Behavior tree

- Các khái niệm cốt lõi của `BehaviorTree.CPP` v4 trong Nav2: nút Hành động (`Action`), Điều kiện (`Condition`), Điều khiển luồng (`PipelineSequence`, `RecoveryNode`, `RoundRobin`) và Trang trí (`RateController`, `DistanceController`).
- Truy vết luồng thực thi của cây XML mặc định cho `navigate_to_pose` và `navigate_through_poses`; cơ chế chiếm quyền (preemption) và hủy mục tiêu.
- Tự viết nút BT C++ tùy chỉnh và giám sát trạng thái cây trực tiếp bằng **Groot2**.

#### 3.7 Bộ chuyển lệnh chuyển động (Motion Command Adapter)

Nav2 chỉ xuất ra ý định vận tốc động học (`cmd_vel` dạng `TwistStamped`), **không phải** lệnh điều khiển cơ cấu chấp hành. Mọi robot thực tế đều phải có một nút **Motion Command Adapter** tường minh nằm sau `VelocitySmoother` và `CollisionMonitor`:

```mermaid
flowchart TD
    Nav2["Nav2 Controller Server"] -->|"cmd_vel_nav (TwistStamped)"| VS["Velocity Smoother"]
    VS -->|"cmd_vel_smoothed"| CM["Collision Monitor<br/>(Đa giác Dừng / Giảm tốc / Tiếp cận)"]
    CM -->|"cmd_vel_safe"| MCA["Motion Command Adapter<br/>(Giới hạn, Động học, Vùng chết, Watchdog, Chế độ)"]
    MCA -->|"API Bản địa / CAN / Serial"| RMI["Giao diện Chuyển động Robot<br/>(Driver Động cơ | ECU Xe | SDK Robot Chân)"]
    RMI --> LowLevel["Bộ Điều khiển Servo / Dáng đi Cấp thấp"]
    RMI -.->|"Trạng thái Thực, Chế độ & Mã lỗi"| MCA
```

Motion Command Adapter bắt buộc đảm nhiệm 4 chốt chặn:
1. **Biến đổi động học & kẹp giới hạn:** VD: đổi `(vx, wz)` → `(tốc_độ_bánh, góc_lái)` theo $\delta = \arctan(L \cdot \omega_z / v_x)$ kèm xử lý vùng chết vận tốc thấp cho xe `P-AK`; đổi `(vx, vy, wz)` → cấu trúc lệnh API dáng đi cho `P-LG`.
2. **Watchdog giám sát độ tươi của lệnh:** lập tức đưa xe về vận tốc 0 có kiểm soát / đóng phanh giữ nếu luồng `cmd_vel_safe` ngừng gửi hoặc tuổi nhãn thời gian `header.stamp` vượt quá `<timeout_ms>` (VD: `100–200 ms`).
3. **Phân xử quyền điều khiển & Quản lý chế độ:** ưu tiên tay cầm điều khiển từ xa (RC/Joystick override) cao nhất, chốt khóa E-stop phần mềm, trình tự bật động cơ / đứng lên / ngồi xuống an toàn và chuyển chế độ lái/dáng đi.
4. **Phản hồi trạng thái & Báo lỗi:** xuất vận tốc đạt được thực tế, chế độ điều khiển hiện hành, cờ bão hòa cơ cấu chấp hành và mã lỗi phần cứng lên `/diagnostics`.

#### 3.8 An toàn và phục hồi trong Nav2

- `CollisionMonitor`: cấu hình các đa giác **Dừng (Stop)**, **Giảm tốc (Slowdown)** và **Tiếp cận động (Approach — theo thời gian tới va chạm TTC)** đọc trực tiếp từ topic cảm biến thô độ trễ thấp (bỏ qua độ trễ dò tia của costmap).
- Cắt gọt hành vi phục hồi cho khớp nền tảng: gỡ bỏ hoàn toàn `Spin` trên xe `P-AK`, cấm `BackUp` nếu phía sau xe là vùng mù không có cảm biến bảo vệ, và giới hạn số lần tự phục hồi trước khi báo lỗi lên tầng Quản lý Nhiệm vụ.

### Bài thực hành Lab

- **LAB-03-01:** Khởi chạy Nav2 trên Gazebo Harmonic (`ros_gz`) với robot mẫu chuẩn dùng `TwistStamped` và kiểm tra toàn bộ chu trình chuyển trạng thái lifecycle.
- **LAB-03-02 [P]:** Dựng mô hình mô phỏng Gazebo Harmonic cho Hồ sơ Nền tảng chính của bạn (plugin động học sát thực tế, quán tính, đa giác footprint, LiDAR 3D/camera chiều sâu/IMU) và chạy thành công mục tiêu điều hướng khép kín đầu tiên *(tích lũy vào Dự án P06)*.
- **LAB-03-03:** Cấu hình `map_server` và `nav2_amcl` (hoặc chế độ định vị của `slam_toolbox`) trên bản đồ tĩnh trong nhà.
- **LAB-03-04 [P]:** Tinh chỉnh costmap toàn cục/cục bộ, đa giác footprint chính xác, xóa vật cản 3D/2D, hàm suy giảm vùng đệm inflation, kèm mặt nạ vùng cấm (`Keepout`) và giới hạn tốc độ (`Speed-Limit`) *(tích lũy vào Dự án P06)*.
- **LAB-03-05 [P]:** Chạy benchmark tự động ma trận 2×2 (tối thiểu 2 Global Planners × 2 Local Controllers, chạy lặp 10 lần cho mỗi kịch bản: qua cửa hẹp, quay đầu ngõ cụt chữ U và phòng nhiều vật cản); thống kê tỷ lệ thành công, thời gian hoàn thành, độ mượt đường đi, sai số bám ngang và khoảng cách gần vật cản nhất *(hoàn tất Dự án P06)*.
- **LAB-03-06:** Tùy biến cây hành vi XML của Nav2 để loại bỏ các hành vi phục hồi sai động học và bổ sung nhánh phục hồi an toàn cho nền tảng *(tích lũy vào Dự án P06)*.
- **LAB-03-07:** Cấu hình đa giác dừng/giảm tốc của `CollisionMonitor` dựa trên công thức quãng đường phanh vật lý (Mạch T1) và đo độ trễ toàn trình từ lúc vật cản xuất hiện đến lúc lệnh vận tốc về 0.
- **LAB-03-08:** Viết một nút BT C++ tùy chỉnh (VD: kiểm tra ngưỡng hiệp phương sai định vị hoặc chuyển chế độ dáng đi/tốc độ trước khi đi qua hành lang hẹp) *(tích lũy vào Dự án P06)*.
- **LAB-03-09 [P]:** Cài đặt trọn vẹn **Motion Command Adapter** cho Hồ sơ Nền tảng của bạn kèm bộ unit test kiểm tra kẹp giới hạn động học, ngắt lệnh quá hạn watchdog, chiếm quyền tay cầm thủ công và chốt lỗi; kiểm chứng trên phần cứng thật (`Mode H`) hoặc trình giả lập phần cứng HIL (`Mode S`) *(hoàn tất Dự án P07)*.

### Sản phẩm bàn giao

- Dự án **P06** (Hệ thống Mô phỏng Nav2 Thích nghi Nền tảng, Cây BT Tùy chỉnh & Báo cáo Benchmark 2×2 Planner/Controller — giải trình lý do cho mọi tham số YAML khác mặc định).
- Dự án **P07** (Gói phần mềm Motion Command Adapter kèm Bộ kiểm thử đơn vị Watchdog & Phân xử Quyền điều khiển).

### Hoạt động theo Mạch xuyên suốt

- **T1:** Đo thực nghiệm (`Mode H`) hoặc mô hình hóa động lực học có biên an toàn ma sát (`Mode S`) quãng đường phanh từ vận tốc cực đại; dùng con số này định kích thước vùng bảo vệ của `CollisionMonitor`.
- **T2:** Đo tải CPU của Nav2 + MPPI và độ rung chu kỳ điều khiển (loop jitter) trên máy tính mục tiêu.
- **T4:** Hoàn thành cột mốc đồ án **CM3**.

### Đánh giá học phần

Người học phải truy vết rành mạch một mục tiêu từ action `NavigateToPose` xuyên qua các máy chủ xuống tới tận lệnh cơ cấu chấp hành bản địa, chẩn đoán đúng một lỗi ngầm được tiêm vào (VD: trễ nhãn thời gian TF, lỗi không xóa được vết vật cản cũ trên costmap, đường đi vi phạm bán kính quay tối thiểu, hoặc `ProgressChecker` ngắt nhầm), và bảo vệ bộ tham số của robot bằng bảng số liệu thực nghiệm.

---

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

---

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

---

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

---

## M07 — Phát Triển Sản Phẩm Robot Tự Hành Đa Nền Tảng

**Thời lượng:** 3 tuần

### Mục tiêu học tập

- Nâng tầm ngăn xếp phần mềm đã tích hợp thành một **sản phẩm phần mềm robot đa nền tảng** được điều khiển thống nhất qua hồ sơ năng lực máy đọc được (`profile.yaml`).
- Thiết kế **Giao diện Lập trình Nhiệm vụ & Viễn trắc (Mission & Telemetry API)** có quản lý phiên bản rõ ràng, tách biệt hoàn toàn hệ thống ROS 2 nội bộ trên xe khỏi các giao diện Điều hành / Quản lý Đội xe bên ngoài.
- Chứng minh tính trừu tượng hóa phần cứng thực chất bằng cách chạy cùng một Mission API và Bộ thực thi Nhiệm vụ trên **hai Hồ sơ Nền tảng khác hẳn nhau** (VD: `P-DD` và `P-AK`, hoặc `P-SS` và `P-LG`).
- Thực thi trọn bộ Kế hoạch Kiểm thử Nghiệm thu Đồ án (`CAP-001` đến `CAP-017` kèm bài test đặc thù nền tảng) với truy vết đầy đủ từ Yêu cầu tới Kết quả đo.
- Biên soạn bộ tài liệu bàn giao hiện trường (khảo sát lắp đặt site mới, vận hành, hiệu chuẩn định kỳ và xử lý sự cố) đủ rõ để một kỹ sư khác không viết code vẫn triển khai được.

### Chủ đề chi tiết

#### 7.1 Kiến trúc sản phẩm

- Biến Hồ sơ Nền tảng (`platform/profile.yaml`) thành hợp đồng cấu hình thời gian thực quyết định việc nạp URDF, mẫu cấu hình planner/controller, giới hạn động học, ngưỡng vượt địa hình và plugin Motion Command Adapter — **loại bỏ hoàn toàn lối viết `#ifdef` chắp vá hay nhân bản kho mã nguồn riêng cho từng mẫu xe**.
- Vạch rõ ranh giới dịch vụ giữa các tầng: Nhận thức/Định vị, Điều hướng, Giao diện Cơ cấu Chấp hành và Quản lý Nhiệm vụ.
- Phân cấp quản lý cấu hình 3 tầng: `Mặc định theo dòng xe (Model Defaults)` → `Cấu hình khu vực chạy (Site Config: bản đồ, gốc ENU, vùng cấm)` → `Hiệu chuẩn riêng từng cá thể xe (Unit Calibration: nội/ngoại tham số, độ lệch bánh/thước lái)`.
- Quản lý phiên bản ngữ nghĩa (`SemVer`) cho giao diện nội bộ, API đối ngoại và lược đồ siêu dữ liệu bản đồ.

#### 7.2 Giao diện bên ngoài và tích hợp Mission Control

- Lựa chọn và lập luận kỹ thuật cho công nghệ cổng giao tiếp Robot – Giao diện người dùng: Foxglove WebSocket / SDK, cầu nối REST/WebSocket của `rmw_zenoh`, gRPC/Protobuf, hoặc cổng FastAPI/WebSocket (tránh phơi trực tiếp toàn bộ luồng DDS thô không bóp băng thông ra mạng Wi-Fi nhà xưởng đông đúc).
- Các nhóm chức năng API cốt lõi:
  - **Quản lý Bản đồ & Khu vực:** liệt kê/chọn nạp bản đồ theo phiên bản, tra cứu gốc tọa độ địa lý ENU, hiển thị lớp vùng cấm đi / vùng giới hạn tốc độ.
  - **Luồng Viễn trắc (đã điều tiết tần số & giới hạn băng thông):** tư thế robot 2D/3D, độ bất định / huy hiệu chất lượng định vị (`G0..G3` / độ khớp bản đồ), quỹ đạo đang bám, vận tốc thực, phần trăm pin (SOC) và tóm tắt sức khỏe hệ thống.
  - **Vòng đời Nhiệm vụ:** tải lên nhiệm vụ chuỗi điểm / tuần tra lặp → **kiểm tra hợp lệ tiền khởi hành (pre-flight validation)** (từ chối ngay các điểm nằm ngoài hàng rào địa lý, trùng ô vật cản/vùng cấm, hoặc đòi hỏi độ cong/độ dốc vượt khả năng hồ sơ xe hiện hành) → `Start`, `Pause`, `Resume`, `Cancel`, `Return-to-Home`.
  - **An toàn Vận hành & Phân quyền:** mã xác thực quyền điều khiển, cơ chế khóa/mở khóa chiếm quyền điều khiển tay rõ ràng, chính sách xử lý khi đứt nhịp tim kết nối (lưu ý: nút "Dừng" trên màn hình từ xa chỉ là **lệnh dừng phần mềm**, không bao giờ được coi là thiết bị thay thế nút E-stop cơ khí tại chỗ).

#### 7.3 Kỹ thuật chất lượng

- Viết đặc tả yêu cầu kỹ thuật kiểm chứng được (`REQ-LOC-xxx`, `REQ-NAV-xxx`, `REQ-SAF-xxx`) kèm tiêu chí Đạt / Không đạt không nhập nhằng.
- Bộ chỉ số KPI độ tin cậy ngoài thực địa: Tỷ lệ hoàn thành điều hướng (%), Quãng đường trung bình giữa hai lần con người phải can thiệp (MDBI), Thời gian phục hồi trung bình (MTTR), Sai số định vị P95 và Tỷ lệ phanh khẩn cấp báo giả.
- Quản lý phát hành: gắn thẻ phiên bản Git, xuất nhật ký phát hành (Release Notes), khóa mã băm container và quy trình hạ cấp khẩn cấp (rollback).

#### 7.4 Tài liệu và vận hành

- Viết các bản **ADR (Architecture Decision Records)** ngắn gọn ghi lại lý do chọn giải pháp và các đánh đổi (VD: *Vì sao chọn FAST-LIO2 + 3D NDT thay vì LIO-SAM*, *Vì sao chọn MPPI Ackermann thay vì RPP*, *Vì sao chọn cầu nối Zenoh/WebSocket thay vì DDS thô*).
- **Sổ tay Triển khai Khu vực Mới (Site Commissioning Runbook):** quy trình chuẩn từng bước khi mang robot tới một nhà máy/khuôn viên khách hàng hoàn toàn mới: khảo sát mốc gốc RTK ENU, quét bản đồ trong nhà/ngoài sân, kiểm tra sai số khép vòng, vẽ vùng cấm và vùng giảm tốc, kiểm tra tầm nhìn chướng ngại âm tại các mép bậc, và chạy nghiệm thu thử tải.
- Cẩm nang kiểm tra hiệu chuẩn định kỳ & bảo trì phòng ngừa.

### Bài thực hành Lab

- **LAB-07-01:** Soạn thảo **Đặc tả Hợp đồng Mission & Telemetry API** có gắn phiên bản (OpenAPI / Protobuf / JSON Schema + bản ADR giải trình kiến trúc cổng giao tiếp) *(tích lũy vào Dự án P13)*.
- **LAB-07-02:** Cài đặt bộ **Kiểm tra Hợp lệ Nhiệm vụ Tiền khởi hành** tự động chặn các nhiệm vụ chứa điểm nằm ngoài hàng rào địa lý, rơi vào vùng cấm/ô vật cản hoặc vi phạm giới hạn Hồ sơ Nền tảng *(tích lũy vào Dự án P13)*.
- **LAB-07-03:** Kết nối Mission & Telemetry API trên robot với giao diện điều hành trực quan (bố cục/panel tùy chỉnh trên Foxglove Studio hoặc Web Dashboard gọn nhẹ) hiển thị bản đồ, tư thế trực tiếp, huy hiệu chất lượng định vị (`G0–G3`), cảnh báo chẩn đoán và bảng bấm giao nhiệm vụ lặp vòng *(tích lũy vào Dự án P13)*.
- **LAB-07-04:** **Chứng minh Trừu tượng hóa Đa nền tảng:** Chạy *cùng một giao diện điều hành và cùng một Mission API* trên **hai Hồ sơ Nền tảng đối lập nhau** (hồ sơ chính của bạn + một hồ sơ thứ hai khác bản chất động học trong Gazebo Harmonic, VD: `P-LG` + `P-AK` hoặc `P-DD` + `P-OM`) mà chỉ cần chuyển file cấu hình `profile.yaml` và gói tham số nền tảng tương ứng *(hoàn tất Dự án P13)*.
- **LAB-07-05:** Thực thi toàn bộ **Kế hoạch Kiểm thử Nghiệm thu Đồ án** (`CAP-001`..`CAP-017` + bài test riêng của nền tảng) và tổng hợp bảng kết quả thống kê đa lượt chạy đối chiếu với ngưỡng đã cam kết.
- **LAB-07-06:** Đóng gói Bản phát hành `v1.0.0` (gắn tag Git, gói cài đặt/container, Sổ tay Triển khai Hiện trường, Hướng dẫn Vận hành & Xử lý Sự cố, cùng Ma trận Truy vết hoàn chỉnh).

### Sản phẩm bàn giao

- Dự án **P13** (API Điều hành Nhiệm vụ Đa nền tảng, Tích hợp Giao diện Người dùng & Báo cáo Kiểm chứng Chạy trên Hai Hồ sơ Robot).
- Trọn bộ Hồ sơ Đồ án Tốt nghiệp (Capstone Package): Tài liệu Kiến trúc Sản phẩm & ADRs, Báo cáo Kết quả Nghiệm thu Điền đủ Số liệu, Tóm tắt Hồ sơ An toàn (Safety Case Summary) và Sổ tay Triển khai & Bảo trì Hiện trường.

### Hoạt động theo Mạch xuyên suốt

- **T1:** Hoàn thiện **Báo cáo Tổng kết Hồ sơ An toàn (Safety Case Summary)** xác nhận mọi mối nguy trong sổ đăng ký đều đã có biện pháp giảm thiểu và bằng chứng kiểm thử.
- **T4:** Hoàn thành hai cột mốc đồ án cuối cùng **CM7** và **CM8**.

### Đánh giá học phần

Một kỹ sư robotics đồng nghiệp chưa từng tham gia viết kho mã của học viên phải có khả năng cài đặt Bản phát hành `v1.0.0` trong mô phỏng (và trên robot thật nếu theo `Mode H`), lập bản đồ nghiệm thu một khu vực mới, giao và tạm dừng/tiếp tục một nhiệm vụ tuần tra đa điểm trên hai loại cơ cấu robot khác nhau, đồng thời chẩn đoán đúng một lỗi cảm biến được tiêm vào **chỉ dựa trên bộ tài liệu hướng dẫn đã viết**.

---

# 5. Chi Tiết Các Mạch Kỹ Thuật Xuyên Suốt

## T1 — Kỹ Thuật An Toàn (Safety Engineering)

An toàn được thiết kế bồi đắp liên tục từ Tuần 1, tuyệt đối không phải phần phụ lục gắn thêm vào Tuần 34.

**Các Chủ đề Kỹ thuật Cốt lõi**

- Nhận diện mối nguy và phân tích rủi ro có cấu trúc: **Sổ đăng ký mối nguy (Hazard Log)**, **FMEA** (Phân tích chế độ lỗi và tác động) và khái niệm **STPA** (Phân tích các hành động điều khiển mất an toàn ở cấp hệ thống).
- **Kiến trúc Bảo vệ Đa tầng (Defense-in-Depth Safety Layers):**
  1. *Tầng 0 (Độc lập Phần cứng):* Nút nhấn nấm E-stop cơ khí, rơ-le an toàn / mạch ngắt mô-men an toàn STO (Safe Torque Off), cảm biến quét laser chuẩn an toàn hoặc cản va cơ khí ngắt trực tiếp nguồn động lực **hoàn toàn không đi qua Linux, Docker hay ROS 2**.
  2. *Tầng 1 (Vi điều khiển / Bảo vệ Nội tại của Hãng):* Watchdog phần cứng của driver động cơ / ECU / SDK robot chân, bảo vệ quá dòng và tự ngắt khi góc nghiêng vượt ngưỡng lật.
  3. *Tầng 2 (Motion Command Adapter):* Watchdog kiểm tra độ tươi nhãn thời gian lệnh (`100–200 ms`), kẹp giới hạn động học, phân xử ưu tiên tay cầm thủ công.
  4. *Tầng 3 (Phản xạ Nhận thức Trực tiếp):* `CollisionMonitor` của Nav2 đọc thẳng đám mây điểm / tia đo khoảng cách thô độ trễ thấp.
  5. *Tầng 4 (Lập kế hoạch Chủ động):* Vùng đệm inflation trên costmap, lớp chi phí địa hình 2.5D, vùng cấm/giới hạn tốc độ và Ngân sách Trôi GNSS.
- **Phương trình Vật lý Quãng đường Dừng:**

  $$d_{\text{stop}}(v) = v \cdot (t_{\text{cảm\_biến}} + t_{\text{tính\_toán}} + t_{\text{truyền\_thông}} + t_{\text{cơ\_cấu\_phanh}}) + \frac{v^2}{2 \cdot a_{\text{phanh,xấu\_nhất}}} + d_{\text{dự\_phòng}}$$

  Bắt buộc đo thực nghiệm trên cả sàn khô lẫn sàn nhẵn (`Mode H`) hoặc mô hình hóa với hệ số suy giảm ma sát bảo thủ (`Mode S`), và dùng làm ràng buộc cứng cho vận tốc tối đa cùng tầm nhìn phát hiện chướng ngại âm.
- **Trạng thái nghỉ an toàn đặc thù theo nền tảng:** Đưa vận tốc về 0 + đóng phanh điện từ giữ xe trên dốc (`P-DD`/`P-SS`/`P-AK`/`P-OM`); giữ tư thế đứng giảm chấn có kiểm soát hoặc hạ thân ngồi xuống êm (`P-LG` — lưu ý: ngắt đột ngột nguồn động cơ khi robot 4 chân đang sải bước chạy sẽ gây sập gầm văng xe mất an toàn!).
- **Nhận thức Tiêu chuẩn An toàn Quốc tế liên quan:** ISO 3691-4 (xe tự hành công nghiệp AMR/AGV), ISO 13482 (robot dịch vụ / chăm sóc cá nhân), ISO 12100 (đánh giá rủi ro máy), ISO 13849-1 (mức hiệu năng an toàn PLd/PLe), IEC 61508. *(Lưu ý: Chương trình đào tạo thực hành kỹ nghệ an toàn tốt nhất, không thay thế cho quy trình cấp chứng chỉ an toàn chức năng pháp lý của tổ chức kiểm định độc lập.)*

**Lịch bàn giao An toàn theo Học phần**

| Học phần | Hạng mục Bàn giao Bắt buộc của Mạch T1 |
|---|---|
| **M00** | Khởi tạo `hazard-log.md` (Mã lỗi, mối nguy, mức độ nghiêm trọng, tần suất, trạng thái nghỉ an toàn theo cơ cấu xe) |
| **M03** | Đo/tính $d_{\text{stop}}(v)$; định cỡ các đa giác `CollisionMonitor`; kiểm chứng thời gian ngắt watchdog của Adapter |
| **M04** | Kiểm chứng dừng xe an toàn khi `LocalizationHealthMonitor` báo `LOST` hoặc hết Ngân sách Trôi GNSS |
| **M05** | Bổ sung chứng minh khóa trần tốc độ trước chướng ngại âm ($d_{\text{stop}} < D_{\text{detect}}$), rủi ro lật trên dốc và mối nguy ngoài trời |
| **M06** | Thực thi kiểm chứng tiêm 6 loại lỗi; đo thời gian phản ứng mạch E-stop phần cứng (`CAP-015`) |
| **M07** | Tổng hợp **Hồ sơ An toàn (Safety Case Summary)** đảm bảo không còn mối nguy Nghiêm trọng/Cao nào chưa được xử lý |

---

## T2 — Khởi Tạo Phần Cứng và Ngân Sách Tính Toán

**Lịch hoạt động**

| Học phần | Hoạt động Bắt buộc của Mạch T2 |
|---|---|
| **M02** | Chạy driver LiDAR 3D & IMU + đồng bộ PTP/chrony trên máy tính mục tiêu (hoặc Docker khóa tài nguyên ở `Mode S`); đo CPU/RAM cơ sở |
| **M03** | Đo tải CPU & độ rung chu kỳ lặp của Nav2 + bộ điều khiển MPPI; thông mạch Giao diện Chuyển động |
| **M04** | Khởi tạo bộ thu GNSS/RTK + luồng NTRIP (hoặc Gazebo NavSat + rosbag RTK thực địa ở `Mode S`) |
| **M05** | Đo chi phí CPU/GPU của bản đồ địa hình 2.5D; chốt phân bổ chạy trên CPU hay GPU |
| **M06** | Đo tổng ngân sách toàn hệ thống ở tải nặng nhất & kiểm thử ngâm nhiệt; đảm bảo **dự phòng ≥ 20–30% CPU & RAM** |

**Biểu mẫu Ngân sách Tính toán (`tracks/t2-hardware-compute/compute-budget.md`)**

| Phân hệ | CPU (% tổng số nhân) | GPU (%) | RAM (MB) | Tần số lặp (Hz) | Độ trễ P95 (ms) | Phần cứng đo / Giới hạn Container |
|---|---:|---:|---:|---:|---:|---|
| Driver LiDAR + lọc tự thân + khử méo | | | | | | |
| 3D LIO / SLAM / Định vị Bản đồ | | | | | | |
| EKF `robot_localization` + chính sách GNSS | | | | | | |
| Địa hình 2.5D + Phát hiện Chướng ngại âm | | | | | | |
| Nav2 (Planner + MPPI/RPP + Costmaps + CM) | | | | | | |
| Motion Command Adapter + Mission Engine | | | | | | |
| Ghi Hộp đen MCAP + Chẩn đoán + Cổng API | | | | | | |
| **Tổng Đỉnh tải / Dự phòng Còn lại (≥ 25%)** | | | | — | — | |

---

## T3 — Đánh Giá Định Lượng, Tập Dữ Liệu và Dữ Liệu Chuẩn (Ground Truth)

**Bộ Chỉ số Đo & Công cụ Chuẩn**

| Lĩnh vực | Các Chỉ số Bắt buộc | Công cụ / Phương pháp Chuẩn |
|---|---|---|
| **Odometry / SLAM** | ATE RMSE/Mean/Max, RPE tịnh tiến (%) & góc quay (độ/100 m) | `evo_ape`, `evo_rpe` (căn chỉnh `SE(3)`) |
| **Định vị** | Sai số vị trí XY & góc Yaw ở P50 / P95 / Max, bán kính & thời gian hội tụ, độ trôi khi mất sóng | Kịch bản chấm điểm đối chiếu Ground Truth |
| **Chất lượng Bản đồ** | Sai số đám mây-đến-đám mây RMSE, độ dày tường phẳng ($\sigma$), độ lệch Z/XY điểm khép vòng | CloudCompare / kịch bản Python Open3D |
| **Điều hướng** | Tỷ lệ thành công (%), tỷ số chiều dài đường đi, tỷ số thời gian, sai số bám ngang, khoảng hở nhỏ nhất (m), MDBI | Trình chạy kịch bản tự động trên Gazebo / thực địa |
| **An toàn** | Quãng đường dừng $d_{\text{stop}}$ (m), độ trễ ngắt E-stop & watchdog (ms), tầm phát hiện chướng ngại âm (m) | Thước/laser đo sàn + log tín hiệu đồng bộ |
| **Thực thi** | Độ trễ toàn trình (ms), CPU (%), GPU (%), độ dốc tăng RAM RSS (MB/giờ) | `ros2_tracing`, `perf`, `tegrastats` / `psutil` |

**Quy tắc Báo cáo Thống kê:** Mọi báo cáo chỉ chọn đúng 1 lượt chạy đẹp nhất ("golden run") đều bị bác bỏ. Mọi kết quả đánh giá bắt buộc ghi rõ tên chỉ số, phương pháp căn chỉnh, mã tập dữ liệu, mã `commit hash` và thống kê qua **N ≥ 5–10 lượt chạy** gồm **giá trị trung bình, độ lệch chuẩn (hoặc P50/P95) và lượt chạy tệ nhất (worst case)**.

---

## T4 — Các Cột Mốc Đồ Án Tích Hợp Cuốn Chiếu (Capstone Milestones)

| Cột mốc | Hoàn thành cuối | Trạng thái Hệ thống Đồ án Kiểm chứng được |
|---|---|---|
| **CM0** | M00 (Tuần 4) | Hồ sơ Nền tảng v1 (`profile.yaml`), chốt Chế độ `Mode H/S`, cây URDF/TF2 chuẩn, kiểm tra xong bag MCAP đầu tiên |
| **CM1** | M01 (Tuần 8) | Bộ lọc ESKF trên đa tạp (đạt chuẩn NEES/NIS), công cụ ICP & đồ thị tư thế bền vững vượt qua toàn bộ unit test |
| **CM2** | M02 (Tuần 13) | Dây chuyền LiDAR+IMU đã hiệu chuẩn tạo được bản đồ 3D/2D khu vực thử nghiệm kèm báo cáo `evo` ATE/RPE |
| **CM3** | M03 (Tuần 18) | Nav2 (`TwistStamped`) chạy khép kín trên Hồ sơ Nền tảng + watchdog của Motion Command Adapter + `CollisionMonitor` đúng cỡ |
| **CM4** | M04 (Tuần 23) | Định vị đa cảm biến hai khung (`map`/`odom`) + Chính sách GNSS `G0–G3` + Ngân sách Trôi + Bàn giao Trong nhà/Ngoài trời |
| **CM5** | M05 (Tuần 28) | Plugin `TraversabilityLayer` 2.5D & phát hiện chướng ngại âm chạy trong Nav2 + Mission Execution Engine lưu bền trạng thái |
| **CM6** | M06 (Tuần 33) | Ngăn xếp tối ưu Composable chạy qua `systemd`/Docker, `/diagnostics`, hộp đen MCAP, vượt 6 bài tiêm lỗi, có cổng CI hồi quy bag |
| **CM7** | M07 (Tuần 35) | Mission & Telemetry API có phiên bản + Giao diện UI điều hành chạy thông suốt trên **hai Hồ sơ Nền tảng** |
| **CM8** | M07 (Tuần 36) | Thực thi xong toàn bộ bài nghiệm thu `CAP-xxx`, ký duyệt Hồ sơ An toàn, phát hành `v1.0.0` & Sổ tay Triển khai Hiện trường |

---

# 6. Danh Mục Dự Án Thực Hành Tổng Hợp (Đóng Gói Từ Chuỗi Bài Lab)

Trong phiên bản v1.2, các Dự án Thực hành Tổng hợp (Master Projects) là **bước đóng gói hoàn thiện cấp sản phẩm trực tiếp từ các bài Lab trong học phần** — giúp loại bỏ việc phải code lặp lại hai lần mà tập trung vào chất lượng kiến trúc, kiểm thử tự động và tài liệu kỹ thuật.

| Mã DA | Tên Dự án Tổng hợp | Đóng gói từ các Lab | Sản phẩm Kỹ thuật Cốt lõi | Học phần |
|---|---|---|---|---|
| **P01** | Bộ công cụ Biến đổi Tọa độ & Động học | `LAB-00-01..03` | Thư viện C++17 Eigen `SE(3)`/quaternion/hiệp phương sai + so sánh dead-reckoning kèm `gtest` | M00 |
| **P02** | Mô hình Robot ROS 2 & Bộ Kiểm tra Cảm biến | `LAB-00-04..06` | Gói `xacro`/URDF mô-đun hóa, kiểm chứng cây TF, quy trình MCAP & công cụ bắt lỗi QoS/timestamp | M00 |
| **P03** | Bộ công cụ Ước lượng Trạng thái & Đồ thị Tư thế | `LAB-01-01..03, 05, 06` | Bản đồ lưới log-odds, MCL, ESKF trên đa tạp có chứng minh NEES/NIS, và đồ thị tư thế bền vững GTSAM/Ceres | M01 |
| **P04** | Benchmark Đăng ký Đám mây điểm | `LAB-01-04`, `LAB-02-04` | ICP tự cài đặt + bộ phân tích suy biến Hessian + báo cáo đối sánh `KISS-ICP` vs. `FAST-LIO2` bằng `evo` | M01–M02 |
| **P05** | Dây chuyền Lập bản đồ LiDAR-Quán tính Tái lập được | `LAB-02-01, 05..07` | Pipeline 3D LIO đã hiệu chuẩn, lọc tự thân, khử méo trên hồ sơ xe mục tiêu kèm báo cáo ATE/RPE đa lượt chạy | M02 |
| **P06** | Ngăn xếp Nav2 Thích nghi Nền tảng & Benchmark | `LAB-03-02, 04..08` | Cấu hình Nav2 `TwistStamped` chuẩn hóa, nút/cây BT tùy chỉnh, và nghiên cứu thực nghiệm 2×2 Planner×Controller | M03 |
| **P07** | Bộ chuyển đổi Lệnh chuyển động (Motion Adapter) | `LAB-03-09` | Cổng cầu nối độc lập ROS 2 → cơ cấu chấp hành thực thi động học, chế độ vận hành, phân xử quyền & ngắt watchdog | M03 |
| **P08** | Hệ thống Định vị & Hợp nhất Đa cảm biến | `LAB-04-01..06` | Odometry nền tảng đã hiệu chuẩn + IMU + định vị bản đồ 3D/2D + hợp nhất GNSS ENU có bù cánh tay đòn | M04 |
| **P09** | Xử lý Suy giảm GNSS & Chuyển tiếp Trong/Ngoài trời | `LAB-04-07..09`, `LAB-05-06` | Node Chính sách Chất lượng `G0–G3`, thực thi Ngân sách Trôi toán học, lọc nhảy tọa độ & bàn giao qua cửa tòa nhà | M04–M05 |
| **P10** | Lớp Costmap Địa hình 2.5D & Chướng ngại âm | `LAB-05-02..05` | Pipeline `grid_map` + plugin C++ `TraversabilityLayer` + phát hiện hố sụt & chứng minh khóa tốc độ an toàn | M05 |
| **P11** | Bộ thực thi Nhiệm vụ Bền vững | `LAB-05-07` (+ `08 ☆`) | Máy trạng thái nhiệm vụ chuỗi điểm/lặp vòng lưu bền qua sự cố (`Pause`/`Resume`/`Cancel`/`RTH`) + ma trận phục hồi | M05 |
| **P12** | Triển khai Sản phẩm, Chẩn đoán & Hồi quy CI | `LAB-06-01..07` | Dịch vụ `systemd`/Docker, benchmark gom node nội tiến trình, hộp đen MCAP, biên bản tiêm lỗi & cổng CI rosbag | M06 |
| **P13** | Sản phẩm Điều hành Nhiệm vụ Đa nền tảng | `LAB-07-01..06` | Mission/Telemetry API có phiên bản, bộ kiểm tra hợp lệ trước chạy & giao diện UI kiểm chứng trên **hai Hồ sơ Nền tảng** | M07 |

Mỗi thư mục / tài liệu `README.md` của Dự án Tổng hợp bắt buộc có đủ 6 phần:
1. Mã Yêu cầu liên kết & các giả định kỹ thuật tường minh.
2. Hồ sơ Nền tảng (`P-xx`) và Chế độ Thực thi (`Mode H` / `Mode S`).
3. Sơ đồ kiến trúc Mermaid kèm luồng dữ liệu & cây TF.
4. Hướng dẫn biên dịch, danh sách phiên bản/commit đã khóa và lệnh chạy kiểm thử tự động (`colcon test`).
5. Bảng kết quả đo đa lượt chạy (chỉ số, phương pháp, tập dữ liệu, số lần chạy $N$, trung bình / P95 / tệ nhất).
6. Phân tích chế độ lỗi, các giới hạn vận hành đã biết và hướng dẫn tái lập thí nghiệm.

---

# 7. Đồ Án Tốt Nghiệp (Capstone) — Robot Tự Hành Di Động

## 7.1 Cấu hình Phần cứng Tham chiếu (`Mode H`) & Bản sao Mô phỏng (`Mode S`)

| Thành phần | Tham chiếu A: Bánh xe / Bánh xích (`P-DD`, `P-SS`, `P-AK`, `P-OM`) | Tham chiếu B: Robot có chân (`P-LG` Bốn chân) | Bản sao Ảo hóa Tương đương cho `Mode S` |
|---|---|---|---|
| **Máy tính Điều hướng Chính** | NVIDIA Jetson Orin NX (16 GB) hoặc x86 Core i7 NUC | Jetson Orin Nano Super / Orin NX (16 GB) | Container Docker giới hạn cứng 6–8 nhân CPU, 8–12 GB RAM (+ GPU nếu có) |
| **Hệ điều hành & Middleware** | Ubuntu 24.04 + ROS 2 Jazzy *(hoặc 22.04 + Humble nếu bị khóa BSP)* | Tương tự (lưu ý cô lập DDS Domain / RMW với mạng nội bộ của SDK hãng!) | Ubuntu 24.04 + ROS 2 Jazzy + Gazebo Harmonic (`ros_gz`) |
| **LiDAR 3D** | Livox Mid-360, Hesai XT16/JT16, hoặc Ouster OS1-32 | Livox Mid-360 hoặc Ouster OS0/OS1 | Cảm biến GPU Ray LiDAR 3D mô phỏng + phát lại rosbag thực địa đa cảm biến |
| **Camera Chiều sâu / RGB** | Stereo / RGB-D (VD: OAK-D Pro, ZED X, RealSense D455) | RealSense D435i / D455 hoặc ZED X Mini | Camera RGB-D mô phỏng + chuỗi dữ liệu ngoài trời thực tế |
| **IMU** | IMU MEMS công nghiệp 6/9 trục (hoặc IMU tích hợp sẵn đồng bộ trong LiDAR) | IMU thân robot + IMU tích hợp của LiDAR | Plugin IMU Gazebo có mô hình nhiễu trắng và trôi bias thực tế |
| **Odometry Nền tảng** | Encoder bánh xe / xích (+ cảm biến góc lái cho `P-AK`) | Odometry động học - tiếp xúc chân từ SDK hãng | Plugin động học có tiêm nhiễu trượt và sai số tỷ lệ |
| **Định vị Toàn cầu GNSS/RTK** | RTK hai anten (VD: u-blox F9P/F9H moving baseline) hoặc F9P đơn + NTRIP | Bộ thu RTK đơn/kép gắn cố định xác định rõ cánh tay đòn | Plugin NavSat tùy chỉnh (tiêm nhiễu đa đường / chuyển trạng thái G0–G3) + bag M2DGR/UrbanNav |
| **Mạch An toàn Độc lập** | Vòng rơ-le E-stop cơ khí + cản va bumper / LiDAR an toàn | E-stop cơ khí / công tắc ngắt sóng RF + dừng giảm chấn bảo vệ của hãng | Bản vẽ sơ đồ mạch phần cứng + kiểm chứng độ trễ watchdog phần mềm & CM |

## 7.2 Kiến trúc Logic Toàn Hệ thống

```mermaid
flowchart TB
    subgraph UI["Tầng Người vận hành & Quản lý Đội xe"]
        RMC["Giao diện Trung tâm Điều hành (Mission Control UI)<br/>(Bản đồ, Tư thế, Huy hiệu G0–G3, Giao Nhiệm vụ, Cảnh báo)"]
    end

    subgraph Onboard["Ngăn xếp Phần mềm Tự hành Trên Xe (ROS 2 Jazzy / Humble)"]
        API["Cổng Giao tiếp Mission & Telemetry API + Kiểm tra Tiền khởi hành"]
        MME["Tầng E: Bộ Thực thi Quản lý Nhiệm vụ<br/>(Máy Trạng thái Bền vững, Lặp vòng, Pause/Resume/RTH, Quản lý Pin)"]
        NAV["Tầng C: Tầng Điều hướng (Nav2)<br/>(Planner, MPPI/RPP Controller, BT, Lớp Địa hình 2.5D, CollisionMonitor)"]
        MCA["Tầng D: Motion Command Adapter<br/>(Động học Hồ sơ Xe, Kẹp Giới hạn, Chế độ, Phân xử Quyền, Watchdog 150ms)"]

        subgraph PercLoc["Tầng A & B: Nhận thức, Lập bản đồ & Định vị"]
            SENS["Driver Cảm biến, Đồng bộ PTP, Lọc Tự thân & Khử méo"]
            TERR["Bản đồ Độ cao 2.5D & Bộ Phát hiện Chướng ngại âm"]
            LOC["Định vị Hai Khung (LIO + EKF Odom/IMU + Bản đồ 3D/2D + Chính sách GNSS G0–G3 & Ngân sách Trôi)"]
        end

        DIAG["Bộ Gom Chẩn đoán & Hộp đen Ghi Sự cố MCAP Tự động"]
    end

    subgraph HW["Phần cứng Robot & Chuỗi An toàn Độc lập"]
        RMI["Driver Động cơ / ECU Xe / SDK Điều khiển Dáng đi Robot Chân"]
        ESTOP["Tầng S: E-Stop Phần cứng / Laser An toàn / Rơ-le STO<br/>(Cắt Trực tiếp — Không Đi Qua Hệ Điều Hành & ROS)"]
        ACT["Cơ cấu Chấp hành: Động cơ Bánh / Xích / Thước lái / Khớp chân & Phanh"]
    end

    RMC <-->|"API Có Phiên bản (Zenoh / WebSocket / gRPC)"| API
    API <--> MME
    MME <--> NAV
    SENS --> TERR --> NAV
    SENS --> LOC --> NAV
    LOC -->|"Sức khỏe Định vị & Ngân sách Trôi"| MME
    NAV -->|"TwistStamped"| MCA
    MCA -->|"Lệnh Bản địa"| RMI --> ACT
    ESTOP ==>|"Ngắt Nguồn Động lực / STO Trực tiếp"| ACT
    PercLoc -.-> DIAG
    NAV -.-> DIAG
    MCA -.-> DIAG
    DIAG -.-> API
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

## 7.4 Bất biến Kiến trúc Sống còn: Tách rời Tham chiếu Toàn cục khỏi Tính liên tục Cục bộ

Một robot tự hành đủ chuẩn ra hiện trường **không bao giờ** được phép phụ thuộc hoàn toàn vào việc luôn có sóng RTK Fixed (`G0`) mới giữ được ổn định điều khiển và tránh va chạm:
- **Điều khiển Quỹ đạo Cục bộ & Tránh Vật cản** bắt buộc vận hành hoàn toàn trong khung tọa độ trơn, liên tục `odom` được nuôi bởi odometry nền tảng, IMU, LIO và nhận thức vật cản / địa hình 3D trực tiếp.
- **Định tuyến Toàn cục & Căn chỉnh Bản đồ** cập nhật bất đồng bộ phép biến đổi `map → odom` tuân theo Chính sách Chất lượng GNSS (`G0–G3`) và logic bàn giao bản đồ trong nhà / ngoài trời, được kiểm soát chặt bởi bộ làm mượt bước nhảy và giới hạn cứng của Ngân sách Trôi.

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

---

# 8. Ma Trận Truy Vết (Traceability Matrix)

| Học phần / Mạch | Chuỗi Bài Lab Cấu thành | Dự án Tổng hợp | Cột mốc Đồ án | Được Kiểm chứng bởi các Bài Nghiệm thu Capstone |
|---|---|---|---|---|
| **M00** | `LAB-00-01` … `06` | `P01`, `P02` | `CM0` | Nền tảng cho toàn bộ (`TF2`, `URDF`, `MCAP`, động học) |
| **M01** | `LAB-01-01` … `07` | `P03`, `P04` (phần 1) | `CM1` | `CAP-001`, `CAP-013` |
| **M02** | `LAB-02-01` … `08` | `P04` (phần 2), `P05` | `CM2` | `CAP-001`, `CAP-006` (nền độ trôi LIO), `CAP-014` |
| **M03** | `LAB-03-01` … `09` | `P06`, `P07` | `CM3` | `CAP-003`, `CAP-008`, `CAP-015`, `CAP-P-xx-01` |
| **M04** | `LAB-04-01` … `09` | `P08`, `P09` (phần 1) | `CM4` | `CAP-002`, `CAP-004`, `CAP-005`, `CAP-006`, `CAP-007`, `CAP-013` |
| **M05** | `LAB-05-01` … `08` | `P09` (phần 2), `P10`, `P11` | `CM5` | `CAP-008`, `CAP-009`, `CAP-010`, `CAP-012`, `CAP-016`, `CAP-P-xx-01` |
| **M06** | `LAB-06-01` … `07` | `P12` | `CM6` | `CAP-011`, `CAP-014`, `CAP-017` |
| **M07** | `LAB-07-01` … `06` | `P13` | `CM7`, `CM8` | Kiểm chứng đa nền tảng + báo cáo tổng thể `CAP-001..017` |
| **T1 (An toàn)** | Tích hợp xuyên suốt M00–M07 | Nằm trong `P07, P09, P10, P12` | `CM0` … `CM8` | `CAP-006`, `CAP-008`, `CAP-009`, `CAP-014`, `CAP-015`, `CAP-016` |

Mọi yêu cầu kỹ thuật của đồ án trong thư mục `capstone/requirements/` phải được đánh mã định danh duy nhất (`REQ-SAF-001`, `REQ-LOC-004`, `REQ-NAV-002`) và liên kết hai chiều trong `capstone/traceability.md` tới bản thiết kế/ADR, gói mã nguồn thực thi và biên bản kết quả `CAP-xxx`.

---

# 9. Khung Đánh Giá Năng Lực (Assessment Framework)

| Hạng mục Đánh giá | Trọng số v1.2 | Điều kiện Chặn Bắt buộc (Mandatory Gate) |
|---|---:|---|
| Lý thuyết, biến đổi toán học & chứng minh tính nhất quán | **18%** | — |
| Kỹ năng cài đặt mã nguồn C++/Python & kiểm thử đơn vị | **25%** | Toàn bộ bài test trên CI phải xanh (Pass) |
| Đọc hiểu mã nguồn mở & phân tích luồng gọi hàm thực tế | **12%** | — |
| Dự án thực hành & kết quả đo lường thống kê đa lượt chạy | **25%** | Không chấp nhận bất kỳ nhận định "nhìn bằng mắt" nào |
| **Kỹ thuật An toàn (Mạch T1 & Kiểm chứng Tiêm lỗi)** | **10%** | **Cổng chặn cứng: Đạt ≥ 75% điểm T1 & 0 mối nguy Cao/Nghiêm trọng tồn đọng** |
| Kiến trúc sản phẩm, hồ sơ ADR & tài liệu triển khai hiện trường | **10%** | Đồng nghiệp độc lập dựng lại và chạy được chỉ qua tài liệu |
| **Tổng cộng** | **100%** | **Tổng điểm ≥ 75/100 và không có Học phần Cốt lõi nào dưới 60/100** |

### Thang đo Năng lực (Áp dụng cho từng hạng mục)

| Cấp độ | Xếp loại | Chuẩn Kỹ thuật Yêu cầu |
|---|---|---|
| **4** | **Chuyên gia (Sẵn sàng cho Sản phẩm)** | Chỉnh sửa và mở rộng sâu bên trong hệ thống một cách sạch sẽ; chủ động dự liệu các tình huống biên và chế độ lỗi; bảo vệ mọi quyết định thiết kế bằng thống kê đa lượt chạy ($N \ge 10$, P95/tệ nhất) và kiểm định tính nhất quán. |
| **3** | **Thành thạo (Proficient)** | Cài đặt, tích hợp và gỡ lỗi chính xác các phân hệ; đo đạc kết quả có tính lặp lại đối chiếu với ngưỡng định lượng. |
| **2** | **Đang phát triển (Developing)** | Chạy được các gói tham chiếu và chỉnh thông số YAML theo kinh nghiệm, nhưng thiếu lập luận toán học, thiếu phân tích lỗi hoặc chỉ đo đơn lẻ *(chưa đủ chuẩn tốt nghiệp Mastery)*. |
| **1** | **Mới bắt đầu (Beginning)** | Làm theo hướng dẫn từng bước; không tự chẩn đoán được lỗi TF/QoS/bộ lọc và không giải thích được phương trình bên trong. |

### Tiêu chí hoàn thành

- Điểm tổng: tối thiểu 75/100.
- Mỗi module lõi: tối thiểu 60/100.
- Hoàn thành mọi lab lõi; mọi lab [P] hoàn thành trên Platform Profile của người học.
- Các kiểm thử nghiệm thu capstone đã thực hiện với bảng chỉ số điền đủ và kết quả có tài liệu.
- Sổ mối nguy đầy đủ; không còn vấn đề an toàn nghiêm trọng chưa giải quyết trong capstone.

### Hồ sơ Minh chứng Bắt buộc cho Mỗi Học phần

1. Ghi chép toán học và kiến trúc súc tích trình bày bằng chính lời văn và sơ đồ của người học.
2. Hồ sơ đọc mã nguồn mở tuân thủ đúng chuẩn 10 câu hỏi tại Mục 13.3.
3. Mã nguồn sạch, khóa rõ phiên bản kèm cấu hình khởi chạy được đóng gói vào (các) Dự án Tổng hợp của học phần.
4. Báo cáo đánh giá định lượng đa lượt chạy tái lập được (ghi rõ chỉ số, phương pháp, tập dữ liệu, mã commit, trung bình / P95 / tệ nhất).
5. Nhật ký mổ xẻ các ca lỗi thực tế đã gặp (post-mortem log) và quy trình tìm ra nguyên nhân gốc rễ.

---

# 10. Khuyến Nghị Phần Mềm và Chuỗi Công Cụ (Toolchain)

| Nhóm Công cụ | Tiêu chuẩn Mặc định Bản v1.2 | Ghi chú / Phương án Tương thích ngược |
|---|---|---|
| **Hệ điều hành & Middleware** | **Ubuntu 24.04 LTS + ROS 2 Jazzy Jalisco** | Phương án lùi: **Ubuntu 22.04 + ROS 2 Humble** *chỉ khi* bị khóa cứng bởi BSP/SDK hãng |
| **Ngôn ngữ Lập trình** | **C++17 / C++20** (node cốt lõi & plugin), **Python 3.12** (công cụ/phân tích) | Khuyên dùng `clang-tidy` / `ament_lint` kiểm tra chất lượng mã |
| **Biên dịch & Kiểm thử** | `colcon`, CMake, `gtest`, `pytest`, `launch_testing` | Đóng gói Dockerfile đa tầng để đảm bảo tái lập môi trường |
| **Mô phỏng** | **Gazebo Harmonic** + cầu nối `ros_gz` | NVIDIA Isaac Sim ☆ cho thử nghiệm thị giác/ngữ nghĩa chân thực cao |
| **Trực quan hóa & Giao diện** | RViz2, **Foxglove Studio**, **Groot2** (Cây hành vi) | Web dashboard tự viết hoặc panel Foxglove tùy biến cho M07 |
| **Toán, Nhóm Lie & Tối ưu** | **Eigen3**, **Sophus** / **manif**, **Ceres Solver**, **GTSAM** | Khóa kỹ phiên bản GTSAM khi dùng chung LIO-SAM / GLIM |
| **Đám mây điểm & Địa hình** | PCL, Open3D, **`grid_map`**, **`Patchwork++`** | `elevation_mapping_cupy` (chạy trong container riêng) hoặc `nvblox` ☆ |
| **SLAM & Định vị** | `slam_toolbox`, `KISS-ICP`, `FAST-LIO2`, `LIO-SAM`, `GLIM`, `robot_localization` | `lidarslam_ros2` / `pcl_localization_ros2` cho định vị khớp bản đồ 3D |
| **Điều hướng** | **ROS 2 Nav2** (bật đồng bộ `TwistStamped` trên toàn bộ máy chủ) | `MPPI`, `SmacPlannerHybrid/Lattice`, `CollisionMonitor` |
| **Tầng Truyền thông RMW** | Cyclone DDS, Fast DDS, hoặc **`rmw_zenoh_cpp`** (Tier-1 từ Kilted; có gói cho Jazzy) | Tinh chỉnh `rmem_max` và danh sách card mạng ở M06 |
| **Dữ liệu & Đánh giá** | `rosbag2` (**MCAP** mặc định trên Jazzy), **`evo`**, CloudCompare | Lưu file bag nặng ngoài Git; chỉ đưa `datasets/catalogue.yaml` vào Git |
| **Đo vết Hiệu năng & CI** | `ros2_tracing` (LTTng), `perf`, `tegrastats`, GitHub Actions / GitLab CI | Cổng kiểm tra ngưỡng hồi quy MCAP tự động trên CI |

## 10.1 Chiến lược Vòng đời Phần mềm & Bản phân phối ROS 2 (Giai đoạn 2026–2029)

- **Lý do chuyển mặc định sang ROS 2 Jazzy ở bản v1.2:** Ubuntu 22.04 và ROS 2 Humble sẽ kết thúc vòng đời hỗ trợ tiêu chuẩn (EOL) vào **tháng 5/2027**. Bất kỳ khóa đào tạo 32–36 tuần nào khởi động từ cuối năm 2026 hoặc trong năm 2027 trên Humble sẽ tốt nghiệp trên một nền tảng vừa hết hạn bảo trì. **Ubuntu 24.04 + ROS 2 Jazzy** được hỗ trợ chính thức tới **tháng 5/2029** (và tạo bước đệm thuận lợi lên các bản LTS tiếp theo của ROS 2).
- **Khi nào sử dụng nhánh tương thích ngược Humble:** Một số SDK phần cứng đóng của hãng (VD: máy tính nội bộ đời cũ trên robot 4 chân hoặc bo mạch khóa ở JetPack 5) vẫn chạy Ubuntu 20.04/22.04. Ngay cả trong tình huống đó, kiến trúc khuyên dùng là chạy toàn bộ ngăn xếp SLAM / Nav2 của bạn bên trong một **container Ubuntu 24.04 + ROS 2 Jazzy** giao tiếp qua DDS/Zenoh hoặc CAN/Ethernet xuống giao diện chuyển động cấp thấp của hãng — chỉ lùi toàn bộ về Humble khi trình điều khiển GPU/BSP nhị phân bắt buộc tuyệt đối.
- **Ba thói quen kỹ thuật chuẩn Jazzy áp dụng ngay từ Ngày 1:**
  1. Dùng `geometry_msgs/msg/TwistStamped` xuyên suốt toàn hệ thống (tự đặt `enable_stamped_cmd_vel: true`, vì mặc định trên Jazzy là `false`) để mọi lệnh vận tốc luôn mang nhãn thời gian phục vụ watchdog của Motion Command Adapter.
  2. Dùng định dạng lưu trữ **MCAP** (`rosbag2_storage_mcap`) thay thế hoàn toàn định dạng `.db3` SQLite3 cũ để chống hỏng file khi sập nguồn đột ngột và đọc tua chỉ mục tốc độ cao.
  3. Dùng **Gazebo Harmonic (`ros_gz`)**; tuyệt đối không xây dựng tài sản mô phỏng mới trên Gazebo Classic 11 đã khai tử.

---

# 11. Tài Liệu Tham Khảo Chuẩn

Ưu tiên đọc tài liệu thiết kế chính thức và bài báo gốc trước, sau đó lần trực tiếp theo luồng thực thi C++ trong mã nguồn.

### ROS 2, Nav2 & Mô phỏng
- Tài liệu chính thức ROS 2 Jazzy: https://docs.ros.org/en/jazzy/ (Humble: https://docs.ros.org/en/humble/)
- Tài liệu & Hướng dẫn nâng cấp Nav2: https://docs.nav2.org/
- Mã nguồn Nav2: https://github.com/ros-navigation/navigation2
- Chuẩn quy ước REPs (REP-103, REP-105, REP-145): https://www.ros.org/reps/rep-0000.html
- Gazebo Harmonic & `ros_gz`: https://gazebosim.org/docs/harmonic và https://github.com/gazebosim/ros_gz
- `ros2_tracing`: https://github.com/ros2/ros2_tracing
- `rmw_zenoh`: https://github.com/ros2/rmw_zenoh

### SLAM, LIO & Nhận diện Địa điểm
- SLAM Toolbox: https://github.com/SteveMacenski/slam_toolbox
- KISS-ICP: https://github.com/PRBonn/kiss-icp
- FAST-LIO2: https://github.com/hku-mars/FAST_LIO (kiểm tra kỹ nhánh port ROS 2 Jazzy/Humble đang hoạt động và khóa mã commit)
- LIO-SAM: https://github.com/TixiaoShan/LIO-SAM (nhánh `ros2`)
- GLIM (3D LIO & Lập bản đồ / Định vị Đa phiên): https://github.com/koide3/glim
- Point-LIO / FAST-LIVO2: https://github.com/hku-mars/Point-LIO và https://github.com/hku-mars/FAST-LIVO2
- RTAB-Map: https://github.com/introlab/rtabmap_ros
- OpenVINS: https://docs.openvins.com/
- Scan Context: https://github.com/gisbi-kim/scancontext

### Ước lượng Trạng thái, Định vị & Địa hình 2.5D
- GTSAM: https://github.com/borglab/gtsam
- Ceres Solver: http://ceres-solver.org/
- Sophus / manif (Nhóm Lie trên C++): https://github.com/strasdat/Sophus và https://github.com/artivis/manif
- `robot_localization`: https://github.com/cra-ros-pkg/robot_localization
- `lidarslam_ros2`: https://github.com/rsasaki0109/lidarslam_ros2
- `grid_map`: https://github.com/ANYbotics/grid_map
- `Patchwork++` (Phân tách mặt đất 3D): https://github.com/url-kaist/patchwork-plusplus-ros
- `elevation_mapping_cupy`: https://github.com/leggedrobotics/elevation_mapping_cupy
- `nvblox`: https://github.com/NVIDIA-ISAAC-ROS/nvblox

### Các Tập Dữ liệu Đa Cảm biến Chuẩn Công khai (Làm mốc chuẩn cho `Mode H` & Dữ liệu chính cho `Mode S`)
- **Newer College Dataset** (LiDAR-Quán tính cầm tay / gắn trên robot 4 chân + Ground Truth quét laser Leica TLS chính xác cỡ milimet).
- **Hilti SLAM Challenge** (công trường / trong nhà / ngoài trời có nhiều hành lang suy biến + Ground Truth máy toàn đạc dưới centimet).
- **M2DGR** (robot mặt đất có đủ LiDAR 3D, IMU, encoder bánh xe, camera, **GNSS/RTK**, chuyển tiếp ngoài sân ↔ vào sảnh tòa nhà).
- **BotanicGarden / Rellis-3D** (địa hình tự nhiên ngoài trời nhiều cây cỏ, đường dốc, rãnh đất phục vụ M05 địa hình & ngữ nghĩa).

### Giáo trình Kinh điển & Bài báo Nền tảng
- Thrun, Burgard, Fox — *Probabilistic Robotics*.
- Barfoot — *State Estimation for Robotics* (tác giả mở miễn phí bản PDF; tài liệu gối đầu giường về `SE(3)` và phép nhiễu trên đa tạp).
- Joan Solà — *Quaternion kinematics for the error-state Kalman filter* (arXiv:1711.02508 — tài liệu chuẩn mực nhất để cài đặt ESKF ở M01).
- Dellaert, Kaess — *Factor Graphs for Robot Perception*.
- Forster và cộng sự — *On-Manifold Preintegration for Real-Time Visual-Inertial Odometry* (IEEE TRO 2017).
- Xu và cộng sự — *FAST-LIO2: Fast Direct LiDAR-Inertial Odometry* (IEEE TRO 2022).
- Macenski và cộng sự — *The Marathon 2: A Navigation System* cùng chuỗi bài báo gốc về *Regulated Pure Pursuit / Smac Planner / MPPI* của Nav2.

### Bổ sung (thư viện, công cụ, sách)

- Thiết kế ROS 2: https://design.ros2.org/
- Cartographer: https://github.com/cartographer-project/cartographer
- ORB-SLAM3: https://github.com/UZ-SLAMLab/ORB_SLAM3
- Point Cloud Library: https://pointclouds.org/
- `elevation_mapping`: https://github.com/ANYbotics/elevation_mapping
- `evo`: https://github.com/MichaelGrupp/evo
- Foxglove: https://foxglove.dev/
- Siegwart, Nourbakhsh, Scaramuzza — *Introduction to Autonomous Mobile Robots*.
- Lynch, Park — *Modern Robotics*.

---

# 12. Nhịp Độ Học Tập Hàng Tuần Gợi Ý

| Hoạt động | Tỷ trọng Thời gian | Trọng tâm Thực hiện |
|---|---:|---|
| Lý thuyết & biến đổi toán học | **20%** | Tự biến đổi công thức trên giấy, xét tính quan sát được, đạo hàm đa tạp |
| Đọc tài liệu thiết kế & lần mã nguồn C++ | **15%** | Vẽ sơ đồ gọi hàm, hợp đồng TF/QoS, tìm các giả định ngầm trong code |
| Tự tay lập trình & tích hợp hệ thống | **40%** | Làm chuỗi bài Lab tích lũy trực tiếp vào Dự án Tổng hợp của học phần |
| Kiểm thử định lượng, tiêm lỗi & vẽ đồ thị `evo` | **20%** | Chạy thực nghiệm lặp đa lượt, kiểm tra NEES/NIS, ATE/RPE, đo vết độ trễ |
| Viết ghi chép kỹ thuật, ADR & cập nhật Sổ Mối nguy | **5%** | Đảm bảo tính truy vết và lưu lại bài học từ các ca lỗi |

**Chu trình 8 Bước chuẩn cho Mọi Chủ đề Lớn:**
1. Đọc bài báo gốc / tài liệu thiết kế chính thức và tự viết lại các phương trình cốt lõi.
2. Vẽ sơ đồ kiến trúc node/luồng (threads), cây tọa độ TF và hợp đồng thông điệp.
3. Chạy gói tham chiếu chuẩn trên một tập dữ liệu công khai có Ground Truth đã khóa phiên bản.
4. Lần theo luồng thực thi C++ thực tế trong mã nguồn (không bao giờ dừng lại ở việc đọc file README).
5. Tự tay viết một phiên bản tối giản độc lập hoặc một plugin/bài test kiểm chứng.
6. Tích hợp lên Hồ sơ Nền tảng Robot của bạn (`Mode H` hoặc `Mode S`).
7. Chủ động bẻ gãy hệ thống (đưa vào hành lang suy biến, làm trượt bánh, rút dây mất sóng, bơm độ trễ) để quan sát tận mắt cách nó thất bại.
8. Ghi lại bảng thống kê đa lượt chạy và cập nhật vào Dự án Tổng hợp + Sổ đăng ký mối nguy.

---

# 13. Cấu Trúc Kho Lưu Trữ Tri Thức & Mã Nguồn (Repository Structure)

```text
slam-nav2-master-curriculum/
|
+-- README.md
+-- LEARNING-ROADMAP.md
+-- CURRICULUM.md
+-- CHANGELOG.md
|
+-- platform/
|   +-- profile.yaml            # Platform Profile đọc được bằng máy + Mode H/S
|   +-- profile-secondary.yaml  # hồ sơ thứ hai (M07)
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

## 13.1 Tiêu chuẩn Ghi chép Bài học
Mỗi bài ghi chép chuyên đề cần trình bày đủ: Phát biểu bài toán → Mô hình toán học & các giả định tường minh → Hệ trục tọa độ & luồng dữ liệu → Khác biệt khi áp dụng lên 5 Hồ sơ Nền tảng (`P-DD`..`P-LG`) → Tham chiếu file/hàm C++ đã kiểm chứng → Các chế độ lỗi & dấu hiệu chẩn đoán → Câu hỏi tự kiểm tra.

## 13.2 Tiêu chuẩn Báo cáo Lab & Dự án
Mỗi hồ sơ Lab / Dự án cần ghi rõ: Mục tiêu → Hồ sơ Nền tảng, Chế độ (`Mode H`/`Mode S`) & mã commit/phiên bản gói → Cấu hình & mã tập dữ liệu đầu vào → Tóm tắt cài đặt → Tiêu chí Đạt cam kết trước khi đo → Bảng kết quả đo đa lượt chạy (trung bình, P95, tệ nhất) → Phân tích các trường hợp lỗi.

## 13.3 Tiêu chuẩn Phân tích Mã nguồn mở (Bộ 10 Câu hỏi Kiểm toán Code)
Khi mổ xẻ bất kỳ gói mã nguồn mở nào (`FAST-LIO2`, `slam_toolbox`, `nav2_mppi_controller`, `robot_localization`, `grid_map`), người học phải trả lời bằng dẫn chứng mã nguồn thực tế cho 10 câu hỏi sau:
1. Gói phần mềm này giải quyết chính xác bài toán ước lượng hay điều khiển nào?
2. Những giả định ngầm nào đang bị viết cứng trong code (mặt đất phẳng, vận tốc không đổi, trục Z thẳng đứng theo trọng trường, định dạng thời gian từng vòng tia, động học toàn hướng)?
3. Mô hình đa luồng / executor và chuỗi gọi hàm callback chính diễn ra như thế nào?
4. Chính xác các topic đầu vào/đầu ra, các phép phát/tra cứu TF và cấu hình QoS là gì?
5. Những thuật toán số học và bộ giải tối ưu cụ thể nào thực sự được gọi bên dưới?
6. Véc-tơ trạng thái và ma trận bất định/hiệp phương sai được tham số hóa nội bộ ra sao?
7. Code phản ứng thế nào khi gặp hình học suy biến, điểm `NaN`, quá hạn chờ TF hoặc nhãn thời gian nhảy vọt?
8. Độ phức tạp tính toán tiệm cận và mức tiêu thụ CPU/RAM thực đo trên phần cứng mục tiêu là bao nhiêu?
9. Những mô-đun nào tái sử dụng chung được cho cả 5 Hồ sơ Nền tảng Robot?
10. Cần phải sửa đổi cụ thể những gì (giấy phép mã nguồn, an toàn đa luồng, bổ sung watchdog, tương thích Jazzy, xuất `/diagnostics`) trước khi được phép đưa lên sản phẩm thương mại?

---

# 14. Chuẩn Năng Lực Đầu Ra Cuối Khóa

Kỹ sư tốt nghiệp chương trình bản v1.2 có đủ năng lực độc lập để:

- Tự thiết lập công thức và cài đặt phép biến đổi trên đa tạp `SE(3)`, bộ lọc ESKF/IEKF, đăng ký đám mây điểm ICP và tối ưu đồ thị nhân tử bền vững, đồng thời chứng minh tính nhất quán thống kê của bộ ước lượng qua NEES/NIS.
- Đánh giá định lượng khách quan các hệ thống SLAM LiDAR 2D, 3D LIO và Visual/VIO bằng `evo`; chẩn đoán chính xác từ dữ liệu xem lỗi bắt nguồn từ phần cứng, đồng bộ thời gian, hiệu chuẩn, khử méo chuyển động hay suy biến hình học.
- Mô hình hóa, hiệu chuẩn thực nghiệm và gán ma trận hiệp phương sai sát thực tế cho odometry bánh xe vi sai, bánh xích, thước lái Ackermann, bánh mecanum và động học chân.
- Thiết kế kiến trúc, tinh chỉnh và mở rộng ngăn xếp ROS 2 Jazzy/Humble Nav2 (`TwistStamped`), lựa chọn cặp bộ lập kế hoạch và bộ điều khiển khớp động học robot có kiểm chứng đối sánh A/B.
- Xây dựng hệ thống định vị tách bạch chuẩn mực giữa tham chiếu toàn cục (`map → odom`) và chuyển động liên tục cục bộ (`odom → base_link`), tích hợp GNSS/RTK có bù cánh tay đòn 3D, Chính sách Chất lượng `G0–G3`, Ngân sách Trôi tính từ thực nghiệm, xử lý êm bước nhảy tọa độ sau mất sóng và bàn giao định vị mượt mà qua cửa tòa nhà.
- Khắc phục điểm mù của costmap 2D phẳng bằng plugin địa hình 2.5D và phát hiện chướng ngại âm đi kèm giới hạn tốc độ tiếp cận khóa chặt theo vật lý quãng đường phanh.
- Tách rời hoàn toàn tầng điều hướng khỏi cơ cấu chấp hành thông qua Motion Command Adapter có bảo vệ watchdog và Hồ sơ An toàn đa tầng (Defense-in-Depth Safety Case).
- Đóng gói và vận hành ngăn xếp phần mềm robot tối ưu hóa nội tiến trình, chạy qua dịch vụ `systemd`/container, có hộp đen ghi sự cố tự động, cổng kiểm thử hồi quy rosbag trên CI, giao diện Mission Control API đa nền tảng và Sổ tay Nghiệm thu Triển khai Hiện trường hoàn chỉnh.

---

# 15. Bảng Thuật Ngữ Chuẩn Hóa (Anh – Việt)

| Thuật ngữ Tiếng Anh | Thuật ngữ Tiếng Việt Chuẩn hóa | Giải nghĩa Kỹ thuật |
|---|---|---|
| SLAM | Định vị và lập bản đồ đồng thời | Bài toán ước lượng đồng thời tư thế của robot và bản đồ môi trường xung quanh |
| Localization | Định vị | Ước lượng tư thế robot so với một bản đồ đã biết trước hoặc hệ quy chiếu toàn cục |
| Odometry | Đo hành trình (Odometry) | Ước lượng chuyển động tương đối tích lũy từ encoder bánh/xích, động học chân, LiDAR, camera hoặc IMU |
| Drift | Độ trôi (sai số tích lũy) | Sai số tích lũy tăng dần không bị chặn của một bộ ước lượng tương đối theo quãng đường/thời gian |
| Loop closure | Đóng vòng | Nhận diện đúng một vị trí đã từng đi qua để tạo ràng buộc toàn cục triệt tiêu độ trôi tích lũy |
| Pose graph / Factor graph | Đồ thị tư thế / Đồ thị nhân tử | Đồ thị xác suất gồm các đỉnh biến trạng thái nối với nhau bằng các nhân tử đo lường / chuyển động |
| Manifold / Lie group | Đa tạp / Nhóm Lie | Không gian cong trơn (như `SO(3)`, `SE(3)`) nơi phép quay và tư thế 3D biến thiên không gặp điểm kỳ dị |
| ESKF / IEKF | Bộ lọc Kalman trạng thái sai số / lặp | Các biến thể lọc Kalman ước lượng nhiễu nhỏ trên không gian tiếp tuyến, nền tảng của các hệ LIO hiện đại |
| Preintegration | Tiền tích phân (IMU) | Tích hợp hàng trăm mẫu IMU tần số cao thành một nhân tử chuyển động tương đối duy nhất giữa hai khung khóa |
| Consistency (NEES / NIS) | Tính nhất quán thống kê | Mức độ trung thực của ma trận hiệp phương sai mà bộ lọc tự báo cáo so với sai số thực tế xảy ra |
| Extrinsic / Intrinsic calibration | Hiệu chuẩn ngoại / Hiệu chuẩn nội | Xác định tư thế 3D tương đối giữa các cảm biến so với xác định tham số quang học/quán tính bên trong cảm biến |
| Time synchronization (PTP / PPS) | Đồng bộ thời gian phần cứng | Căn chỉnh đồng hồ của các cảm biến và máy tính chủ về chung một gốc thời gian không bị trôi lệch |
| Deskewing | Khử méo chuyển động | Hiệu chỉnh đám mây điểm LiDAR bù lại chuyển động liên tục của robot diễn ra trong suốt một chu kỳ quét |
| Geometric degeneracy | Suy biến hình học | Cấu trúc môi trường nghèo đặc trưng (hành lang dài trơn, sân phẳng trống) làm mất khả năng quan sát một số bậc tự do |
| Costmap & Inflation | Bản đồ chi phí & Vùng đệm | Lưới chi phí di chuyển 2D kèm lớp suy giảm chi phí hàm mũ quanh vật cản để giữ khoảng hở an toàn |
| Footprint | Đường bao hình học robot | Đa giác 2D mô tả đúng biên dạng thân robot dùng để kiểm tra va chạm theo góc hướng thực |
| Holonomic / Non-holonomic | Toàn hướng / Phi toàn hướng | Khả năng phát vận tốc trượt ngang tức thời độc lập với góc hướng mũi xe (VD: xe bánh omni đối lập với xe Ackermann) |
| `TwistStamped` | Lệnh vận tốc gắn nhãn thời gian | Bản tin vận tốc đính kèm `header.stamp` giúp tầng chấp hành kiểm tra độ tươi và ngắt lệnh quá hạn |
| Motion Command Adapter | Bộ chuyển đổi lệnh chuyển động | Cổng trung gian dịch lệnh vận tốc từ Nav2 sang lệnh cơ cấu chấp hành bản địa an toàn, đúng giới hạn động học |
| Ground segmentation | Phân tách mặt đất | Tách các điểm bề mặt đất / mặt dốc 3D khỏi vật cản dương trước khi tính bản đồ độ cao và costmap |
| Traversability | Khả năng vượt địa hình | Thước đo định lượng mức độ an toàn và dễ dàng khi một lớp cơ cấu robot đi qua mặt dốc, gồ ghề hoặc bậc thềm |
| Semantic traversability | Khả năng vượt địa hình ngữ nghĩa | Kết hợp phân lớp ảnh camera (cỏ mềm, nước, mặt đường) với hình học 3D để phân biệt vật cản mềm đi xuyên được với vật cản cứng |
| Negative obstacle | Chướng ngại âm | Mối nguy hiểm nằm thấp hơn mặt sàn di chuyển (hố sụt, miệng cầu thang đi xuống, mép sàn nâng kho hàng, rãnh sâu) |
| RTK Fixed / RTK Float | RTK Fixed / RTK Float | Nghiệm định vị vệ tinh đã chốt nguyên đa trị chính xác cỡ centimet so với nghiệm số thực độ chính xác cỡ decimet |
| Correction age | Tuổi dữ liệu hiệu chỉnh (RTCM) | Khoảng thời gian trôi qua kể từ lần cuối cùng bộ thu trên xe nhận được gói hiệu chỉnh hợp lệ từ trạm tham chiếu |
| Lever arm | Cánh tay đòn (anten GNSS) | Véc-tơ lệch tâm 3D từ `base_link` tới tâm pha anten GNSS, bắt buộc bù qua góc nghiêng IMU khi xe lắc/leo dốc |
| Drift budget | Ngân sách trôi cho phép | Quãng đường hoặc thời gian tối đa tính bằng toán học mà robot được phép tự chạy bằng ước lượng cục bộ sau khi mất GNSS |
| Behavior Tree (BT) | Cây hành vi | Cấu trúc điều khiển phân cấp phản ứng dùng để điều phối tác vụ điều hướng và kịch bản tự phục hồi trong Nav2 |
| Watchdog | Bộ giám sát thời gian sống | Bộ định thời phần cứng hoặc phần mềm cưỡng bức đưa robot về trạng thái dừng an toàn ngay khi luồng lệnh/nhịp tim bị ngắt |
| STO / Hardware E-stop | Ngắt mô-men an toàn / Dừng khẩn cấp | Mạch an toàn vật lý cắt trực tiếp nguồn động lực động cơ hoàn toàn không phụ thuộc hệ điều hành hay phần mềm ROS |
| Hazard log & Safety case | Sổ đăng ký mối nguy & Hồ sơ an toàn | Hồ sơ kỹ thuật có cấu trúc liên kết mọi mối nguy đã nhận diện với giải pháp giảm thiểu và bằng chứng kiểm thử thực tế |
| Black-box flight recorder | Bộ ghi hộp đen sự cố | Bộ ghi xoay vòng MCAP tự động giữ lại dữ liệu cảm biến thô băng thông cao trước và sau thời điểm xảy ra lỗi hoặc E-stop |
| ATE / RPE | Sai số quỹ đạo tuyệt đối / tương đối | Bộ chỉ số chuẩn đánh giá độ chính xác toàn cục và tốc độ trôi cục bộ của quỹ đạo đối chiếu với dữ liệu chuẩn |
| Mode H / Mode S | Chế độ Phần cứng đầy đủ / Mô phỏng + Tập dữ liệu thực | Hai lộ trình thực thi được chấp thuận của chương trình (robot vật lý + RTK thực đối chiếu với Gazebo Harmonic + rosbag thực địa) |
| HIL | Kiểm thử phần cứng trong vòng lặp | Kiểm thử khép kín máy tính nhúng / bộ điều khiển thật tương tác trực tiếp với cảm biến và môi trường vật lý ảo hóa |

---

## Nguyên Tắc Kết Luận

Mục tiêu tối hậu của chương trình này **không bao giờ** là đào tạo thợ chạy nhanh các gói SLAM và Nav2 có sẵn của bên thứ ba. Mục tiêu của chương trình là làm chủ sâu sắc nền tảng toán học, mô hình vật lý cảm biến, ràng buộc động học, các chế độ suy biến/hỏng hóc và ranh giới kiến trúc phần mềm bên dưới chúng — đủ sâu để tự tay thiết kế, thích nghi, gỡ lỗi và kiểm chứng một hệ thống robot tự hành thuộc **bất kỳ** cơ cấu di chuyển nào ngoài đời thực, và chứng minh một cách thuyết phục bằng con số đo lường lặp lại được rằng hệ thống đó **vận hành hiệu quả** và **an toàn**.

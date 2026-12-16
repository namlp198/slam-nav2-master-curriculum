<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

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

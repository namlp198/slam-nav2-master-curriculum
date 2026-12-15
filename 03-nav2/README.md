<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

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

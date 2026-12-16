# Kiến trúc logic capstone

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

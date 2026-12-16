<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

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

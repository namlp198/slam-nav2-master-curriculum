<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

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

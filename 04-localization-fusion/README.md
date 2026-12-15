<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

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

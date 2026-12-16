<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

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

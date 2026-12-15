<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->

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

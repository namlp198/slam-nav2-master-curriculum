<!-- Tách từ CURRICULUM.md -->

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

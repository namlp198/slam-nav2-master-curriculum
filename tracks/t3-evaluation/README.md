<!-- Tách từ CURRICULUM.md -->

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

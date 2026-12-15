<!-- Tách từ CURRICULUM.md -->

## T3 — Đánh giá, dataset và ground truth

**Chỉ số**

| Lĩnh vực | Chỉ số | Công cụ / phương pháp |
|---|---|---|
| Odometry / SLAM | ATE, RPE (tịnh tiến và quay), trôi trên 100 m | `evo` |
| Định vị | Sai số vị trí và hướng so với ground truth; thời gian hội tụ; tỉ lệ thất bại | Script riêng + ground truth |
| Bản đồ | Sai số cloud-to-cloud, độ dày tường, nhất quán vòng | CloudCompare hoặc script |
| Điều hướng | Tỉ lệ thành công, thời gian hoàn thành, tỉ lệ độ dài đường đi, sai số bám, khoảng hở tối thiểu, số lần can thiệp trên km | Bộ chạy kịch bản |
| An toàn | Quãng đường dừng, thời gian phản ứng E-stop | Đo trên phần cứng |
| Thời gian chạy | Độ trễ, CPU, GPU, RAM | Công cụ tracing |

**Lựa chọn ground truth**

- Trong nhà: motion capture, điểm mốc khảo sát, máy toàn đạc, bản đồ offline chất lượng cao.
- Ngoài trời: RTK trên bộ thu độc lập, điểm kiểm tra khảo sát, máy toàn đạc.

**Dataset**

- Dataset công khai có ground truth phù hợp cảm biến của bạn (ví dụ KITTI, Newer College, Hilti SLAM Challenge, M2DGR; kiểm tra giấy phép và độ khớp cảm biến).
- Dataset riêng: ít nhất một chuỗi trong nhà và một chuỗi ngoài trời cho mỗi Platform Profile, kèm hiệu chuẩn và ground truth, được lập danh mục trong repository.

**Quy tắc:** mọi báo cáo phải liệt kê chỉ số, phương pháp, dataset và số lần chạy. Báo cáo trung bình, độ phân tán và trường hợp xấu nhất, không chỉ lần chạy tốt nhất.

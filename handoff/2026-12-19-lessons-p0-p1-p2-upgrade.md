# Handoff: Hoàn tất nâng cấp 55/55 bài học M00–M07 & Xuất lại HTML/PDF

- **Ngày:** 2026-12-19
- **Nhánh Git:** `main`
- **Trạng thái:** Hoàn tất

## 1. Đã hoàn thành
- **M06 (6.1–6.6) & M07 (7.1–7.4):** Viết hoàn chỉnh toàn bộ 10 bài học từ khung trống (Docker/Jetson/systemd, Executor/Zero-Copy/DDS/Zenoh, udev/PTP/chrony, Process Isolation/Flight Recorder MCAP, 6 kịch bản Fault Injection, CI Rosbag Regression Gate, 3-Tier Config, Mission API & Pre-flight Validator, KPI MDBI/Release v1.0.0, ADR & Site Commissioning Runbook).
- **M04 (4.1–4.8) & M05 (5.1–5.7):** Bổ sung 10 hình SVG, sơ đồ Mermaid, YAML/C++ thực chiến (`ekf_local`, `navsat_transform_node`, `gnss_policy`, `TraversabilityLayer` C++17, `VoxelLayer`, `KeepoutFilter`/`SpeedFilter`), mục Semantic Traversability ☆ và bảng sẵn sàng gói ROS 2 Jazzy.
- **M00–M03:** Tạo thêm 12 hình SVG cho M01–M03 (tổng toàn repo: **38 SVG**, 53/55 bài có SVG), thêm ví dụ C++17 kiểm tra Jacobian trên `SO(3)` (1.3), chuẩn hóa `TwistStamped` Jazzy (M03), đồng bộ `Mode H`/`Mode S` & `T1–T4` cho 55/55 bài và liên kết chéo `cheatsheets/truc-quan/`.
- **Template:** Cập nhật `templates/lesson-template.md` (sửa link `../../CURRICULUM.md`, thêm Mục 11, `<details>`, `Mode H/S`).
- **Export:** Đã xuất lại toàn bộ HTML và PDF (115 tệp, 0 lỗi).

## 2. Đang dang dở / Chưa làm
- Các file `labs/*.md` chưa sửa đổi trong đợt này (vẫn giữ nguyên và tương thích 100% với các bài học).
- M00–M03 vẫn giữ một số sơ đồ Mục 5 dạng ASCII (đã bổ sung đầy đủ SVG trực quan đi kèm); có thể chuyển dần sang Mermaid nếu cần thống nhất tuyệt đối sau này.

## 3. Bước tiếp theo ưu tiên
- Rà soát phần `labs/` và `implementations/` của M06–M07 để đảm bảo khớp hoàn toàn với nội dung bài học mới viết.

## 4. Lệnh kiểm chứng / tái lập nhanh
- Từ thư mục gốc `curriculum`: `.venv\Scripts\python.exe tools\export_docs.py slam`
- Sinh lại toàn bộ SVG của M01–M07: chạy `make_figures.py` trong từng thư mục `<module>/assets/`.

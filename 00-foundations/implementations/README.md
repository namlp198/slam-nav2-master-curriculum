# implementations/ — mã nền cho lab M00

| Thư mục | Dùng cho | Nội dung |
|---|---|---|
| `p01_transforms/` | LAB-00-01 | **Bạn tự viết** (C++/Eigen), xem đề lab |
| `lab-00-02/` | LAB-00-02 | `test_rot.py` (đặc tả), bạn viết `rot.py` |
| `lab-00-03/` | LAB-00-03 | `test_deadreck.py` (đặc tả), bạn viết `deadreck.py` |
| `lab-00-04/` | LAB-00-04 | `urdf_check.py` + test + ví dụ; bạn viết xacro cho robot của mình |
| `lab-00-05/` | LAB-00-05 | `sim_sensors.py`: nguồn IMU/odom/point cloud giả lập |
| `lab-00-06/` | LAB-00-06 | `fault_injector.py`, `sensor_audit.py`, `audit_core.py` + test |
| `reference/` | LAB-00-02, 00-03 | Lời giải tham khảo. **Chỉ xem sau khi bạn đã tự làm và có số đo.** |

Quy ước: `test_*.py` là đặc tả nghiệm thu; sửa code, không sửa test (trừ khi bạn ghi rõ lý do trong báo cáo).
Chạy toàn bộ test lời giải/hạ tầng để kiểm tra môi trường: `bash env/linux/check-labs.sh`.

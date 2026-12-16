# implementations/ — mã nền cho lab M04

Chỉ dùng **thư viện chuẩn Python** (≥ 3.10); không cần ROS hay numpy. LAB-04-02 dùng `mini_linalg` của M01, nên phải đặt `01-estimation-slam-math/implementations/common` vào `PYTHONPATH`.

| Thư mục | Dùng cho | Hạ tầng cho sẵn | Bạn viết |
|---|---|---|---|
| `lab-04-01/` | LAB-04-01 [P] | `sim_odom.py`, `test_odom_calib.py` | `odom_calib.py` |
| `lab-04-02/` | LAB-04-02 [P] | `sim_fusion.py`, `test_ekf2d.py` | `ekf2d.py` |
| `lab-04-03/` | LAB-04-03 | `sim_world.py`, `test_mcl.py` | `mcl.py` |
| `lab-04-04/` | LAB-04-04 | `test_geodesy.py` | `geodesy.py` |
| `lab-04-05/` | LAB-04-05 | `test_map_odom.py` | `map_odom.py` |
| `lab-04-06/` | LAB-04-06 | `test_tf_audit.py` | `tf_audit.py` |
| `lab-04-07/` | LAB-04-07 | `sim_outage.py`, `test_gnss_policy.py` | `gnss_policy.py` |
| `lab-04-08/` | LAB-04-08 | `test_health_monitor.py` | `health_monitor.py` |
| `lab-04-09/` | LAB-04-09 ☆ | `test_handover.py` | `handover.py` |
| `reference/lab-04-0x/` | Mọi lab | Lời giải tham khảo. **Chỉ xem sau khi bạn đã tự làm và có số đo.** | — |

Cách chạy một lab (ví dụ LAB-04-02), từ thư mục gốc repo:

```bash
cd 04-localization-fusion/implementations/lab-04-02
PYTHONPATH=../../../01-estimation-slam-math/implementations/common python3 test_ekf2d.py -v
```

Các lab khác chạy trực tiếp: `python3 test_<tên>.py -v`. Test dùng module của **bạn** ở thư mục lab. Chạy thử với lời giải tham khảo để kiểm tra môi trường: `bash env/linux/check-labs.sh`.

Quy ước: `test_*.py` là đặc tả nghiệm thu; sửa code, không sửa test (trừ khi ghi rõ lý do trong báo cáo). Các bước dùng ROS 2, `robot_localization`, AMCL/NDT, GNSS thật, robot ngoài trời hoặc bag nằm trong tài liệu lab và **chưa được tác giả chạy thử**; tên tham số/gói cần xác minh theo bản bạn cài.

# implementations/ — mã nền cho lab M05

Chỉ dùng **thư viện chuẩn Python** (≥ 3.10); không cần ROS hay numpy. Mỗi lab độc lập, không cần `common`.

| Thư mục | Dùng cho | Hạ tầng cho sẵn | Bạn viết |
|---|---|---|---|
| `lab-05-01/` | LAB-05-01 | `sim_dyn.py`, `test_tracker.py` | `tracker.py` |
| `lab-05-02/` | LAB-05-02 | `sim_terrain.py`, `test_elevation_map.py` | `elevation_map.py` |
| `lab-05-03/` | LAB-05-03 (và nền cho LAB-05-04) | `test_traversability.py` | `traversability.py` |
| (không có) | LAB-05-04 [P] | Lab C++/Nav2, không có mã nền Python; dùng `to_costmap_byte`, `speed_factor` của LAB-05-03 làm đặc tả | — |
| `lab-05-05/` | LAB-05-05 | `sim_scan.py`, `test_negative_obstacle.py` | `negative_obstacle.py` |
| `lab-05-06/` | LAB-05-06 | `sim_route.py`, `test_outdoor_e2e.py` | `outdoor_e2e.py` |
| `lab-05-07/` | LAB-05-07 | `test_mission_fsm.py` | `mission_fsm.py` |
| `lab-05-08/` | LAB-05-08 ☆ | `test_battery_mission.py` | `battery_mission.py` |
| `reference/lab-05-0x/` | Mọi lab | Lời giải tham khảo. **Chỉ xem sau khi bạn đã tự làm và có số đo.** | — |

Cách chạy một lab (ví dụ LAB-05-01), từ thư mục gốc repo:

```bash
cd 05-advanced-navigation/implementations/lab-05-01
python3 test_tracker.py -v
```

Test dùng module của **bạn** ở thư mục lab. Chạy thử với lời giải tham khảo để kiểm tra môi trường: `bash env/linux/check-labs.sh`.

Quy ước: `test_*.py` là đặc tả nghiệm thu; sửa code, không sửa test (trừ khi ghi rõ lý do trong báo cáo). Các bước dùng ROS 2, Nav2 (custom layer, Speed Filter, Keepout), cảm biến 3D, GNSS, robot thật hoặc bag nằm trong tài liệu lab và **chưa được tác giả chạy thử**; tên tham số/gói cần xác minh theo bản bạn cài. Giá trị trong `PROFILES` (LAB-05-03) và các hằng nhiệt/pin là điểm xuất phát minh họa, phải hiệu chuẩn cho robot thật.

# implementations/ — mã nền cho lab M03

Chỉ dùng **thư viện chuẩn Python** (≥ 3.10); không cần ROS hay numpy. Mỗi lab độc lập, không cần `common`.

| Thư mục | Dùng cho | Hạ tầng cho sẵn | Bạn viết |
|---|---|---|---|
| (không có) | LAB-03-01, 03-02, 03-03, 03-08 | Lab ROS 2/Nav2/C++, không có mã nền | — |
| `lab-03-04/` | LAB-03-04 [P] | `test_costmap.py` | `costmap.py` |
| `lab-03-05/` | LAB-03-05 [P] | `sim_track.py`, `test_nav_metrics.py` | `nav_metrics.py` |
| `lab-03-06/` | LAB-03-06 | `sim_nav.py`, `test_bt.py` | `bt.py` |
| `lab-03-07/` | LAB-03-07 | `sim_brake.py`, `test_monitor.py` | `monitor.py` |
| `lab-03-09/` | LAB-03-09 [P] | `test_adapter.py` | `adapter.py` |
| `reference/lab-03-0x/` | Mọi lab trên | Lời giải tham khảo. **Chỉ xem sau khi bạn đã tự làm và có số đo.** | — |

Cách chạy một lab (ví dụ LAB-03-06), từ thư mục gốc repo:

```bash
cd 03-nav2/implementations/lab-03-06
python3 test_bt.py -v
```

Test dùng module của **bạn** (`bt.py` ở thư mục lab). Chạy thử với lời giải tham khảo để kiểm tra môi trường: `bash env/linux/check-labs.sh`.

Quy ước: `test_*.py` là đặc tả nghiệm thu; sửa code, không sửa test (trừ khi ghi rõ lý do trong báo cáo). Các bước dùng ROS 2, Nav2, Gazebo, robot thật hoặc HIL nằm trong tài liệu lab và **chưa được tác giả chạy thử**; tên tham số/plugin Nav2 cần xác minh theo bản bạn cài.

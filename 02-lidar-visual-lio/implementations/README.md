# implementations/ — mã nền cho lab M02

Chỉ dùng **thư viện chuẩn Python** (≥ 3.10); không cần ROS hay numpy. Các test M02 còn dùng `mini_linalg` của M01, nên phải đặt cả hai thư mục `common` vào `PYTHONPATH`.

| Thư mục | Dùng cho | Hạ tầng cho sẵn | Bạn viết |
|---|---|---|---|
| `common/geo3d.py` | Mọi lab | `quat_to_R`, `R_to_quat` (xyzw), `horn_rotation(A, B)`, `rot_angle`, `vadd`, `vsub` | — |
| `lab-02-01/` | LAB-02-01 | `sim_lidar.py`, `test_deskew.py` | `deskew.py` |
| `lab-02-02/` | LAB-02-02 | `sim_calib.py`, `test_calib.py` | `calib.py` |
| (không có) | LAB-02-03 | Lab ROS 2 (SLAM Toolbox), không có mã nền | — |
| `lab-02-04/` | LAB-02-04 (và LAB-02-06) | `sim_traj.py`, `test_traj_eval.py` | `traj_eval.py` |
| `lab-02-05/` | LAB-02-05 [P] | `sim_li.py`, `test_li_calib.py` | `li_calib.py` |
| `lab-02-06/` | LAB-02-06 [P] | `test_runtime_stats.py` | `runtime_stats.py` |
| `lab-02-07/` | LAB-02-07 [P] | `sim_disturb.py`, `test_selffilter.py` | `selffilter.py` |
| `lab-02-08/` | LAB-02-08 ☆ | `sim_scene3d.py`, `test_degeneracy.py` | `degeneracy.py` |
| `reference/lab-02-0x/` | Mọi lab | Lời giải tham khảo. **Chỉ xem sau khi bạn đã tự làm và có số đo.** | — |

Cách chạy một lab (ví dụ LAB-02-04), từ thư mục gốc repo:

```bash
cd 02-lidar-visual-lio/implementations/lab-02-04
PYTHONPATH=../common:../../../01-estimation-slam-math/implementations/common python3 test_traj_eval.py -v
```

Test dùng module của **bạn** (`traj_eval.py` ở thư mục lab). Chạy thử với lời giải tham khảo để kiểm tra môi trường: `bash env/linux/check-labs.sh`.

Quy ước: `test_*.py` là đặc tả nghiệm thu; sửa code, không sửa test (trừ khi ghi rõ lý do trong báo cáo). Ngưỡng thống kê được chọn để lời giải tham khảo qua với biên rộng. Các bước dùng ROS 2, dữ liệu thật hoặc công cụ bên thứ ba (SLAM Toolbox, KISS-ICP, FAST-LIO2, `evo`, driver) nằm trong tài liệu lab và **chưa được tác giả chạy thử**.

# implementations/ — mã nền cho lab M01

Mọi thứ ở đây chỉ dùng **thư viện chuẩn Python** (≥ 3.10) nên chạy được trên WSL2/Ubuntu trần, không cần ROS hay numpy. Bạn được phép dùng numpy trong lời giải của mình.

| Thư mục | Dùng cho | Hạ tầng cho sẵn | Bạn viết |
|---|---|---|---|
| `common/mini_linalg.py` | Tất cả | Ma trận (list), `solve`, `inv`, `eig_sym`, `so3_exp/log`, `so3_right_jacobian`, `hat` | — |
| `lab-01-01/` | LAB-01-01 | `test_grid.py` | `grid.py` |
| `lab-01-02/` | LAB-01-02 | `test_bayes.py` | `bayes.py` |
| `lab-01-03/` | LAB-01-03 | `sim_imu_pos.py`, `test_eskf.py` | `eskf.py` |
| `lab-01-04/` | LAB-01-04 | `sim_scans.py`, `test_icp.py` | `icp.py` |
| `lab-01-05/` | LAB-01-05 | `sim_posegraph.py`, `test_posegraph.py` | `posegraph.py` |
| `lab-01-06/` | LAB-01-06 | `test_ate.py` (dùng `posegraph.py` và `sim_posegraph.py` của lab 01-05) | `ate.py` |
| `lab-01-07/` | LAB-01-07 ☆ | `sim_imu.py`, `test_preint.py` | `preint.py` |
| `reference/lab-01-0x/` | Mọi lab | Lời giải tham khảo. **Chỉ xem sau khi bạn đã tự làm và có số đo.** | — |

Cách chạy một lab (ví dụ LAB-01-04):

```bash
cd 01-estimation-slam-math/implementations/lab-01-04
PYTHONPATH=../common python3 test_icp.py -v        # test dùng module của BẠN (icp.py ở thư mục này)
```

Chạy thử với lời giải tham khảo (để kiểm tra môi trường): `bash env/linux/check-labs.sh`.

Quy ước: `test_*.py` là đặc tả nghiệm thu; sửa code, không sửa test (trừ khi bạn ghi rõ lý do trong báo cáo). Các thông số ngưỡng thống kê (NEES/NIS, Monte Carlo) được chọn để lời giải tham khảo qua với biên rộng; nếu test thống kê của bạn thất bại, hãy xem lại giả định trước khi nới ngưỡng.

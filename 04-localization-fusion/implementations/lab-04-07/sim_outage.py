"""Mô phỏng suy giảm GNSS cho LAB-04-07 (cho sẵn)."""
SIGMA = {"rtk_fixed": 0.02, "rtk_float": 0.3, "dgps": 1.0, "standalone": 3.0, "none": None}


def make_epochs(T, dt, schedule, corr_loss_at=None):
    """schedule: [(t_bắt_đầu, fix_type), ...] theo thứ tự thời gian. corr_loss_at: thời điểm mất hiệu chỉnh (tuổi tăng từ đó).
    Trả list (t, fix_type, sigma, corr_age)."""
    out, k = [], 0
    while k * dt <= T + 1e-9:
        t = k * dt
        ft = [f for (ts, f) in schedule if ts <= t][-1]
        age = 0.5 if corr_loss_at is None or t < corr_loss_at else 0.5 + (t - corr_loss_at)
        out.append((t, ft, SIGMA[ft], age))
        k += 1
    return out


def odom_lateral_error(distance, drift_percent):
    """Sai số ngang xấu nhất của odometry cục bộ sau quãng đường `distance` (m): drift%·distance."""
    return drift_percent / 100.0 * distance

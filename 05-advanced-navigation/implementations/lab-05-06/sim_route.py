"""Mô phỏng chạy tuyến ngoài trời với lịch chất lượng GNSS (CHO SẴN, không sửa).
Robot đi dọc tuyến dài `route_len` m. Sai số ngang thật `e`:
 - Khi chính sách cho phép dùng GNSS và có fix: e = SIGMA_TRUE[fix] (bám theo GNSS).
 - Ngược lại: e trôi thêm drift_pct/100 mỗi mét đi được (dead-reckoning)."""
SIGMA_TRUE = {"rtk_fixed": 0.03, "rtk_float": 0.2, "dgps": 0.8, "standalone": 2.5, "none": None}


def fix_at(schedule, t):
    cur = schedule[0][1]
    for t0, f in schedule:
        if t >= t0:
            cur = f
    return cur


def run(policy, schedule, route_len=300.0, v_nom=1.0, drift_pct=1.0, dt=0.5, T=900.0):
    """policy.step(fix_type, ds) -> (use_gnss: bool, speed_factor: float)."""
    t = s = 0.0
    e = SIGMA_TRUE["rtk_fixed"]
    log = []
    ds_last = 0.0
    while t < T and s < route_len:
        fix = fix_at(schedule, t)
        use, sf = policy.step(fix, ds_last)
        sf = max(0.0, min(1.0, sf))
        ds = v_nom * sf * dt
        if use and SIGMA_TRUE.get(fix) is not None:
            e = SIGMA_TRUE[fix]
        else:
            e += drift_pct / 100.0 * ds
        s += ds
        ds_last = ds
        t += dt
        log.append(dict(t=t, s=s, e=e, fix=fix, use=use, sf=sf))
    return log

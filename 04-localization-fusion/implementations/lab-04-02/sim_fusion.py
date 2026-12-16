"""Mô phỏng cho LAB-04-02/05 (cho sẵn): quỹ đạo thật, odometry skid-steer (ω bị trượt χ), gyro có bias, GNSS có ngoại lai."""
import math
import random


def make_run(seed=1, T=40.0, chi=0.7, odom_hz=10, gyro_hz=50, gnss_hz=1.0, odom_v_sigma=0.02, odom_w_sigma=0.03,
             gyro_sigma=0.005, gyro_bias=0.002, gnss_sigma=0.05, outliers=(), v_scale=1.0, gnss_from=0.0, gnss_to=1e9):
    """Trả dict:
      events: danh sách (t, loại, dữ liệu) đã sắp theo thời gian; loại ∈ {'odom' (v, w), 'gyro' (w), 'gnss' (x, y)}
      truth:  hàm t → (x, y, yaw, v, w)
    outliers: danh sách (t_gnss, dx, dy) cộng vào phép đo GNSS gần t đó (nhảy)."""
    rng = random.Random(seed)

    def vw(t):
        v = 1.0 + 0.3 * math.sin(0.3 * t)
        w = 0.35 * math.sin(0.25 * t) + 0.15 * math.sin(0.7 * t)
        return v, w

    dt = 0.005
    states, x, y, th = [], 0.0, 0.0, 0.0
    n = int(T / dt) + 1
    for k in range(n):
        t = k * dt
        v, w = vw(t)
        states.append((x, y, th, v, w))
        x += v * math.cos(th + 0.5 * w * dt) * dt
        y += v * math.sin(th + 0.5 * w * dt) * dt
        th += w * dt

    def truth(t):
        return states[min(n - 1, int(round(t / dt)))]

    ev = []
    for k in range(1, int(T * odom_hz) + 1):
        t = k / odom_hz
        _, _, _, v, w = truth(t)
        ev.append((t, "odom", (v_scale * v + rng.gauss(0, odom_v_sigma), chi * w + rng.gauss(0, odom_w_sigma))))
    for k in range(1, int(T * gyro_hz) + 1):
        t = k / gyro_hz
        ev.append((t, "gyro", (truth(t)[4] + gyro_bias + rng.gauss(0, gyro_sigma),)))
    for k in range(1, int(T * gnss_hz) + 1):
        t = k / gnss_hz
        if not (gnss_from <= t <= gnss_to):
            continue
        tx, ty = truth(t)[:2]
        dx = dy = 0.0
        for (to, ox, oy) in outliers:
            if abs(to - t) < 0.5 / gnss_hz:
                dx, dy = ox, oy
        ev.append((t, "gnss", (tx + dx + rng.gauss(0, gnss_sigma), ty + dy + rng.gauss(0, gnss_sigma))))
    ev.sort(key=lambda e: e[0])
    return {"events": ev, "truth": truth, "T": T}


def replay(ekf, run, cfg):
    """Chạy EKF trên các sự kiện. cfg: dict với khóa tùy chọn
       'use_odom_w' (mặc định True), 'use_gyro' (True), 'use_gnss' (False), 'r_odom_v', 'r_odom_w', 'r_gyro', 'r_gnss',
       'gate' (None hoặc d² cho GNSS). Trả dict {'pos_err': [...], 'yaw_err': [...], 'rejected': int}."""
    import math as _m
    t_prev = 0.0
    pos_err, yaw_err = [], []
    for (t, kind, d) in run["events"]:
        ekf.predict(t - t_prev)
        t_prev = t
        if kind == "odom":
            if cfg.get("use_odom_w", True):
                ekf.update_odom(d[0], d[1], cfg.get("r_odom_v", 4e-4), cfg.get("r_odom_w", 9e-4))
            else:
                ekf.update(["v"], [d[0]], [[cfg.get("r_odom_v", 4e-4)]])
        elif kind == "gyro" and cfg.get("use_gyro", True):
            ekf.update_gyro(d[0], cfg.get("r_gyro", 1e-4))
        elif kind == "gnss" and cfg.get("use_gnss", False):
            ekf.update_position(d[0], d[1], cfg.get("r_gnss", 0.0025), gate=cfg.get("gate"))
        if t > run["T"] * 0.25:
            tx, ty, tth, _, _ = run["truth"](t)
            pos_err.append(_m.hypot(ekf.x[0] - tx, ekf.x[1] - ty))
            yaw_err.append(abs((ekf.x[2] - tth + _m.pi) % (2 * _m.pi) - _m.pi))
    return {"pos_err": pos_err, "yaw_err": yaw_err, "rejected": ekf.rejected}

"""Bộ mô phỏng cho LAB-01-03 (hạ tầng cho sẵn, không sửa): robot 2D với IMU 50 Hz và đo vị trí 5 Hz.

Trạng thái thật x = [px, py, vx, vy, theta, bg].
IMU: wm = omega + bg + n_g ;  am = lực riêng trong frame thân + n_a   (không có trọng lực trong 2D).
Bias gyro là bước ngẫu nhiên. Đo vị trí: z = p + n_z.
"""
import math
import random

DEFAULT = dict(
    dt=0.02, T=20.0, pos_every=10,          # đo vị trí mỗi 10 mẫu IMU = 5 Hz
    sig_g=0.01,                              # rad/s (rời rạc, mỗi mẫu)
    sig_a=0.10,                              # m/s²  (rời rạc, mỗi mẫu)
    sig_bg=0.0005,                           # rad/s mỗi bước (bước ngẫu nhiên của bias)
    sig_z=0.50,                              # m
    P0_diag=(0.25, 0.25, 0.04, 0.04, 0.04, 0.0004),   # phương sai của sai số khởi tạo ước lượng
)


def propagate(x, wm, am, dt):
    """Chuyển trạng thái danh định một bước (cùng công thức bộ lọc phải dùng)."""
    px, py, vx, vy, th, bg = x
    c, s = math.cos(th), math.sin(th)
    ax, ay = c * am[0] - s * am[1], s * am[0] + c * am[1]
    return [px + vx * dt + 0.5 * ax * dt * dt, py + vy * dt + 0.5 * ay * dt * dt,
            vx + ax * dt, vy + ay * dt, th + (wm - bg) * dt, bg]


def _wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def simulate(seed, **kw):
    """Trả dict: truth[k], imu[k]=(wm, am), pos[k]=z hoặc None, x0_est, P0 (đường chéo), params."""
    p = dict(DEFAULT)
    p.update(kw)
    rng = random.Random(seed)
    n = int(round(p["T"] / p["dt"]))
    x = [0.0, 0.0, 1.0, 0.0, 0.0, 0.02]
    truth, imu, pos = [list(x)], [], [None]
    for k in range(n):
        t = k * p["dt"]
        omega = 0.4 * math.sin(0.15 * t)
        a_body = (0.5 * math.sin(0.3 * t) + 0.3, 0.4 * math.cos(0.2 * t))
        wm = omega + x[5] + rng.gauss(0, p["sig_g"])
        am = (a_body[0] + rng.gauss(0, p["sig_a"]), a_body[1] + rng.gauss(0, p["sig_a"]))
        imu.append((wm, am))
        # truth tiến theo đầu vào không nhiễu (omega + bg cho gyro, a_body cho accel)
        x = propagate(x, omega + x[5], a_body, p["dt"])
        x[5] += rng.gauss(0, p["sig_bg"])
        truth.append(list(x))
        if (k + 1) % p["pos_every"] == 0:
            pos.append((x[0] + rng.gauss(0, p["sig_z"]), x[1] + rng.gauss(0, p["sig_z"])))
        else:
            pos.append(None)
    sd = [math.sqrt(v) for v in p["P0_diag"]]
    t0 = truth[0]
    x0_est = [t0[i] + rng.gauss(0, sd[i]) for i in range(6)]
    return dict(truth=truth, imu=imu, pos=pos, x0_est=x0_est, P0=list(p["P0_diag"]), params=p)


def error(x_true, x_est):
    """Sai số 6 chiều e = x_true ⊟ x_est (góc được wrap)."""
    e = [x_true[i] - x_est[i] for i in range(6)]
    e[4] = _wrap(e[4])
    return e

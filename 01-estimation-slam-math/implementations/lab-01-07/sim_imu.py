"""Dữ liệu IMU tổng hợp cho LAB-01-07 (hạ tầng cho sẵn). Mẫu IMU = (omega_đo[3], accel_đo[3]) trong frame thân."""
import math
import random


def make_imu(T=1.0, dt=0.005, bg=(0.0, 0.0, 0.0), ba=(0.0, 0.0, 0.0), sig_g=0.0, sig_a=0.0, seed=0):
    """Chuyển động trơn bất kỳ; đo = giá trị thật + bias + nhiễu trắng rời rạc (σ mỗi mẫu)."""
    rng = random.Random(seed)
    out = []
    for k in range(int(round(T / dt))):
        t = k * dt
        w = (0.3 * math.sin(2 * t) + 0.2, 0.2 * math.cos(3 * t), 0.5 + 0.1 * math.sin(t))
        a = (1.0 + 0.5 * math.sin(3 * t), 0.3 * math.cos(2 * t), 9.81 + 0.2 * math.sin(5 * t))
        out.append((tuple(w[i] + bg[i] + rng.gauss(0, sig_g) for i in range(3)),
                    tuple(a[i] + ba[i] + rng.gauss(0, sig_a) for i in range(3))))
    return out

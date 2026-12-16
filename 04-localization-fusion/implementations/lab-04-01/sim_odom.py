"""Mô phỏng odometry vi sai cho LAB-04-01 (cho sẵn).

Robot thật có bán kính bánh trái/phải khác danh định và vệt bánh thật khác danh định:
    E_d = r_phải / r_trái   (sai số đường kính),   E_b = b_thật / b_danh_định   (sai số vệt bánh).
Bán kính trung bình giữ nguyên danh định: r_trái = 2r0/(1+E_d), r_phải = E_d·r_trái.
Bộ điều khiển chạy hình vuông CHỈ theo odometry (đi thẳng đến khi odom đo L, quay đến khi odom đo ±90°),
nên sai số của odometry hiện ra thành sai số vị trí thật cuối hình vuông."""
import math
import random


def simulate_square(L, direction, Ed=1.0, Eb=1.0, b_nom=0.4, cal=None, noise=0.0, rng=None, steps=400):
    """Chạy một hình vuông cạnh L. direction = +1 (ngược chiều kim đồng hồ, CCW) hoặc −1 (CW).
    cal = (scale_trái, scale_phải, b_cal) là hiệu chuẩn áp dụng cho odom (mặc định danh định (1, 1, b_nom)).
    noise: độ lệch chuẩn nhiễu nhân của mỗi bước bánh (0 = tất định). Trả (ex, ey, eyaw): sai số cuối so với điểm xuất phát
    trong khung xuất phát (x dọc cạnh đầu tiên), eyaw chuẩn hóa về (−π, π]."""
    r0 = 1.0
    rl = 2 * r0 / (1 + Ed)
    rr = Ed * rl
    b_act = Eb * b_nom
    sl, sr, b_odom = cal if cal is not None else (1.0, 1.0, b_nom)
    kl, kr = rl / (r0 * sl), rr / (r0 * sr)        # hệ số true/odom của từng bánh sau hiệu chuẩn
    rng = rng or random.Random(0)
    x = y = th = 0.0

    def move(dl_odom, dr_odom):
        nonlocal x, y, th
        dl = dl_odom * kl * (1 + noise * rng.gauss(0, 1) if noise else 1.0)
        dr = dr_odom * kr * (1 + noise * rng.gauss(0, 1) if noise else 1.0)
        ds, dth = (dl + dr) / 2.0, (dr - dl) / b_act
        x += ds * math.cos(th + dth / 2)
        y += ds * math.sin(th + dth / 2)
        th += dth

    for _ in range(4):
        for _ in range(steps):
            move(L / steps, L / steps)
        arc = b_odom * (math.pi / 2) / 2.0           # mỗi bánh đi b·θ/2 khi quay tại chỗ
        for _ in range(steps):
            move(-direction * arc / steps, direction * arc / steps)
    eyaw = (th - 0.0 + math.pi) % (2 * math.pi) - math.pi
    return x, y, eyaw

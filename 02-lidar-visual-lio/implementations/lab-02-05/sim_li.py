"""Dữ liệu LiDAR–IMU tổng hợp cho LAB-02-05 (hạ tầng cho sẵn).

Thân IMU quay với vận tốc góc ω_I(t) (trong khung IMU). LiDAR gắn cứng: R_W_L(t) = R_W_I(t)·R_IL, tức ω_I = R_IL·ω_L.
Mẫu LiDAR có nhãn thời gian t_s nhưng thực ra đo ở thời điểm t_s + t_d (quy ước bài 2.5 mục 4.6).

make_data trả:
  imu   : [(t, ω_đo[3])] ở rate_imu Hz
  lidar : [(t_s, R_W_L_đo)]  ở lidar_hz Hz   (hướng của LiDAR odometry, khung thế giới của chính nó)
  truth : dict(R_IL, t_d)
"""
import math
import random

import mini_linalg as ml


def omega_true(t, axes='full'):
    wz = 1.0 * math.sin(2 * math.pi * 0.27 * t + 2.0) + 0.25 * math.sin(2 * math.pi * 0.9 * t)
    if axes == 'yaw':
        return (0.0, 0.0, wz)
    wx = 0.8 * math.sin(2 * math.pi * 0.35 * t) + 0.3 * math.sin(2 * math.pi * 0.9 * t + 1.0)
    wy = 0.6 * math.sin(2 * math.pi * 0.5 * t + 0.5) + 0.25 * math.sin(2 * math.pi * 0.77 * t)
    return (wx, wy, wz)


def make_data(R_IL, t_d, T=20.0, rate_imu=200.0, lidar_hz=10.0, sig_g=0.0, sig_rot=0.0, seed=0, axes='full'):
    rng = random.Random(seed)
    df = 0.002
    n = int((T + 1.0) / df) + 2
    Rs = [ml.eye(3)]
    for i in range(n):
        w = omega_true((i + 0.5) * df, axes)
        Rs.append(ml.matmul(Rs[-1], ml.so3_exp([x * df for x in w])))

    def R_I(t):
        i = max(0, min(n, int(t / df)))
        w = omega_true(i * df, axes)
        return ml.matmul(Rs[i], ml.so3_exp([x * (t - i * df) for x in w]))

    imu = []
    for k in range(int(T * rate_imu)):
        t = k / rate_imu
        w = omega_true(t, axes)
        imu.append((t, tuple(x + rng.gauss(0, sig_g) for x in w)))
    lidar = []
    for k in range(int(T * lidar_hz)):
        ts = k / lidar_hz
        R = ml.matmul(R_I(ts + t_d), R_IL)
        if sig_rot:
            R = ml.matmul(R, ml.so3_exp([rng.gauss(0, sig_rot) for _ in range(3)]))
        lidar.append((ts, R))
    return imu, lidar, {'R_IL': R_IL, 't_d': t_d}

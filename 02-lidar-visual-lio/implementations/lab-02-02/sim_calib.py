"""Bộ mô phỏng bảng hiệu chuẩn cho LAB-02-02 (hạ tầng cho sẵn).

Camera: K = (fx, fy, cx, cy), méo xuyên tâm (k1, k2) trên tọa độ chuẩn hóa: x_d = x (1 + k1 r² + k2 r⁴).
Bảng: 9×6 góc, ô vuông 4 cm, nằm trên mặt phẳng Z = 0 của hệ bảng. Tư thế (R, t): X_cam = R·X_board + t.
"""
import math
import random

import mini_linalg as ml

K_TRUE = (620.0, 615.0, 322.0, 238.0)
DIST_TRUE = (-0.12, 0.03)
SIZE = (640, 480)
COLS, ROWS, SQ = 9, 6, 0.04


def board_points():
    return [(c * SQ, r * SQ) for r in range(ROWS) for c in range(COLS)]


def _project(K, dist, R, t, X):
    fx, fy, cx, cy = K
    p = [sum(R[i][j] * X[j] for j in range(3)) + t[i] for i in range(3)]
    x, y = p[0] / p[2], p[1] / p[2]
    r2 = x * x + y * y
    f = 1 + dist[0] * r2 + dist[1] * r2 * r2
    return (fx * x * f + cx, fy * y * f + cy)


def random_pose(rng, tilt_deg):
    ax = math.radians(rng.uniform(-tilt_deg, tilt_deg))
    ay = math.radians(rng.uniform(-tilt_deg, tilt_deg))
    az = math.radians(rng.uniform(-25, 25))
    R = ml.matmul(ml.so3_exp([0, 0, az]), ml.matmul(ml.so3_exp([0, ay, 0]), ml.so3_exp([ax, 0, 0])))
    cx_b, cy_b = (COLS - 1) * SQ / 2, (ROWS - 1) * SQ / 2
    tz = rng.uniform(0.55, 1.1)
    # đặt tâm bảng quanh trục quang, lệch ngẫu nhiên nhỏ
    ctr = [rng.uniform(-0.12, 0.12), rng.uniform(-0.08, 0.08), tz]
    rc = [sum(R[i][j] * (cx_b, cy_b, 0.0)[j] for j in range(3)) for i in range(3)]
    t = [ctr[i] - rc[i] for i in range(3)]
    return R, t


def make_views(n, noise=0.0, seed=0, tilt_deg=35.0, K=K_TRUE, dist=DIST_TRUE):
    rng = random.Random(seed)
    obj = board_points()
    views = []
    for _ in range(n):
        R, t = random_pose(rng, tilt_deg)
        img = []
        for (X, Y) in obj:
            u, v = _project(K, dist, R, t, (X, Y, 0.0))
            img.append((u + rng.gauss(0, noise), v + rng.gauss(0, noise)))
        views.append({'obj': obj, 'img': img, 'R_true': R, 't_true': t})
    return views

"""Quỹ đạo tổng hợp cho LAB-02-04 (hạ tầng cho sẵn). Một tư thế = (t, p[3], q[4]) với q = (x, y, z, w) như TUM/ROS."""
import math
import random

import geo3d as g3
import mini_linalg as ml


def _pose(t, p, R):
    return (t, tuple(p), g3.R_to_quat(R))


def make_gt(n=400, dt=0.1, seed=0):
    """Đường cong 3D trơn, tốc độ ≈ 1 m/s, hướng theo tiếp tuyến, thêm chút roll/pitch."""
    out = []
    p = [0.0, 0.0, 0.0]
    yaw = 0.0
    for i in range(n):
        t = 100.0 + i * dt
        yaw += dt * (0.25 * math.sin(0.07 * i) + 0.08)
        pitch = 0.05 * math.sin(0.03 * i)
        roll = 0.04 * math.sin(0.05 * i + 1.0)
        R = ml.matmul(ml.so3_exp([0, 0, yaw]), ml.matmul(ml.so3_exp([0, pitch, 0]), ml.so3_exp([roll, 0, 0])))
        out.append(_pose(t, p, R))
        step = ml.matvec(R, [1.0 * dt, 0.0, 0.0])
        p = [p[k] + step[k] for k in range(3)]
    return out


def make_line(n=1001, length=100.0, dt=0.1):
    return [(100.0 + i * dt, (length * i / (n - 1), 0.0, 0.0), (0.0, 0.0, 0.0, 1.0)) for i in range(n)]


def transform(traj, R, t, scale=1.0):
    """T' = (c R, t) áp lên mọi tư thế: p' = c R p + t, R' = R R_i."""
    out = []
    for (ts, p, q) in traj:
        pn = g3.vadd([scale * x for x in ml.matvec(R, list(p))], t)
        Rn = ml.matmul(R, g3.quat_to_R(q))
        out.append((ts, tuple(pn), g3.R_to_quat(Rn)))
    return out


def add_noise(traj, sigma, seed=0):
    rng = random.Random(seed)
    return [(ts, tuple(x + rng.gauss(0, sigma) for x in p), q) for (ts, p, q) in traj]


def odometry_with_yaw_bias(traj, yaw_bias_per_step):
    """Tích lũy chuyển động tương đối của GT nhưng cộng một độ lệch yaw nhỏ mỗi bước ⇒ drift hướng."""
    out = [traj[0]]
    Rc = g3.quat_to_R(traj[0][2])
    pc = list(traj[0][1])
    for k in range(1, len(traj)):
        Rg0, Rg1 = g3.quat_to_R(traj[k - 1][2]), g3.quat_to_R(traj[k][2])
        d = ml.matmul(ml.transpose(Rg0), Rg1)
        dt_ = ml.matvec(ml.transpose(Rg0), g3.vsub(list(traj[k][1]), list(traj[k - 1][1])))
        pc = g3.vadd(pc, ml.matvec(Rc, dt_))
        Rc = ml.matmul(ml.matmul(Rc, d), ml.so3_exp([0, 0, yaw_bias_per_step]))
        out.append((traj[k][0], tuple(pc), g3.R_to_quat(Rc)))
    return out


def to_tum(traj):
    return '\n'.join('%.6f %.9f %.9f %.9f %.9f %.9f %.9f %.9f' % ((t,) + tuple(p) + tuple(q)) for (t, p, q) in traj) + '\n'

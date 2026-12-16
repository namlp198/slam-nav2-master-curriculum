"""Bộ mô phỏng LiDAR quay 3D cho LAB-02-01 (hạ tầng cho sẵn).

Cảnh: căn phòng hộp x∈[−5,5], y∈[−3,3], z∈[−1,2] (cảm biến ở gốc lúc t0). Cảm biến chuyển động với **twist không đổi**
trong khung thân ξ = (ωx, ωy, ωz, vx, vy, vz): T_W(t) = Exp((t − t0)·ξ). Mỗi cột (góc phương vị) được bắn ở thời điểm
riêng, nên scan bị méo; điểm trả về là trong **khung cảm biến tại thời điểm đo của chính nó**.

Điểm = (x, y, z, t_abs, ring). t_abs là thời gian tuyệt đối (giây).
"""
import math
import random

import mini_linalg as ml

BOX = ((-5.0, 5.0), (-3.0, 3.0), (-1.0, 2.0))
T0 = 1000.0
PERIOD = 0.1


def _exp_se3(xi, s):
    """(R, p) của Exp(s·ξ)."""
    w = [s * xi[0], s * xi[1], s * xi[2]]
    v = [s * xi[3], s * xi[4], s * xi[5]]
    th = math.sqrt(sum(x * x for x in w))
    R = ml.so3_exp(w)
    k = ml.hat(w)
    k2 = ml.matmul(k, k)
    if th < 1e-8:
        a, b = 0.5, 1.0 / 6
    else:
        a, b = (1 - math.cos(th)) / (th * th), (th - math.sin(th)) / (th ** 3)
    V = ml.add(ml.add(ml.eye(3), ml.scale(k, a)), ml.scale(k2, b))
    return R, ml.matvec(V, v)


def pose_at(xi, t, t0=T0):
    """Tư thế cảm biến trong thế giới tại thời điểm t: (R, p)."""
    return _exp_se3(xi, t - t0)


def _ray_box(o, d):
    best = 1e18
    for ax in range(3):
        if abs(d[ax]) < 1e-12:
            continue
        lo, hi = BOX[ax]
        r = (hi - o[ax]) / d[ax] if d[ax] > 0 else (lo - o[ax]) / d[ax]
        best = min(best, r)
    return best


def box_distance(p):
    """Khoảng cách từ điểm thế giới tới mặt phòng gần nhất (0 nếu nằm đúng trên tường/sàn/trần)."""
    return min(min(abs(p[a] - BOX[a][0]), abs(p[a] - BOX[a][1])) for a in range(3))


def scan(xi, t0=T0, period=PERIOD, rings=8, cols=360, elev_deg=(-15.0, 15.0), noise=0.0, seed=0):
    rng = random.Random(seed)
    elevs = [math.radians(elev_deg[0] + (elev_deg[1] - elev_deg[0]) * k / (rings - 1)) for k in range(rings)]
    pts = []
    for c in range(cols):
        t = t0 + period * c / cols
        R, p = pose_at(xi, t, t0)
        az = 2 * math.pi * c / cols
        for k, el in enumerate(elevs):
            d = (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))
            dw = ml.matvec(R, d)
            r = _ray_box(p, dw) + (rng.gauss(0, noise) if noise else 0.0)
            pts.append((r * d[0], r * d[1], r * d[2], t, k))
    return pts


def emit(points, convention, t0=T0, period=PERIOD):
    """Mô phỏng cách driver ghi thời gian: trả (ts, header_stamp). ts là cột thời gian của từng điểm *như driver gửi*.

    'rel_start_s'   : giây, offset từ đầu scan, header.stamp = đầu scan
    'rel_start_ns'  : nano giây, offset từ đầu scan, header.stamp = đầu scan
    'rel_end_s'     : giây, offset ≤ 0 tính từ cuối scan, header.stamp = cuối scan
    'abs_s_start'   : giây tuyệt đối, header.stamp = đầu scan
    'abs_s_end'     : giây tuyệt đối, header.stamp = cuối scan
    """
    t_end = max(p[3] for p in points)
    if convention == 'rel_start_s':
        return [p[3] - t0 for p in points], t0
    if convention == 'rel_start_ns':
        return [(p[3] - t0) * 1e9 for p in points], t0
    if convention == 'rel_end_s':
        return [p[3] - t_end for p in points], t_end
    if convention == 'abs_s_start':
        return [p[3] for p in points], t0
    if convention == 'abs_s_end':
        return [p[3] for p in points], t_end
    raise ValueError(convention)


CONVENTIONS = ('rel_start_s', 'rel_start_ns', 'rel_end_s', 'abs_s_start', 'abs_s_end')

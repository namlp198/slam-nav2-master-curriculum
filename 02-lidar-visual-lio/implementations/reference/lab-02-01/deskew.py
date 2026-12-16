"""LAB-02-01: lời giải tham khảo (chỉ xem sau khi bạn đã tự làm)."""
import math

import geo3d as g3
import mini_linalg as ml


def absolute_times(ts, stamp, period):
    """Đổi cột thời gian của driver thành giây tuyệt đối.
    - đơn vị: nếu độ rộng (max−min) lớn hơn 1000 chu kỳ thì coi là nano giây;
    - nếu giá trị cùng cỡ header.stamp (|giá trị| ≥ 0.5·|stamp|, stamp lớn) thì đã là thời gian tuyệt đối;
    - còn lại là offset (từ đầu hoặc từ cuối scan): tuyệt đối = stamp + offset."""
    span = max(ts) - min(ts)
    k = 1e-9 if span > 1000 * period else 1.0
    v = [t * k for t in ts]
    if abs(stamp) > 1.0 and min(abs(x) for x in v) >= 0.5 * abs(stamp):
        return v
    return [stamp + x for x in v]


def check_cloud(points, period, rmin, rmax):
    n = len(points)
    valid = 0
    rings = set()
    ts = []
    mono = True
    last = -float('inf')
    for (x, y, z, t, ring) in points:
        rings.add(ring)
        ts.append(t)
        if t < last:
            mono = False
        last = t
        if all(math.isfinite(c) for c in (x, y, z)):
            r = math.sqrt(x * x + y * y + z * z)
            if rmin <= r <= rmax:
                valid += 1
    return {'n_total': n, 'n_valid': valid, 'n_invalid': n - valid,
            't_min': min(ts), 't_max': max(ts), 'span': max(ts) - min(ts),
            'monotonic': mono, 'rings': sorted(rings)}


def se3_exp(xi):
    """xi = (ωx, ωy, ωz, vx, vy, vz) → (R, t) với t = V v, V = I + (1−cosθ)/θ² K + (θ−sinθ)/θ³ K²."""
    w = list(xi[:3])
    v = list(xi[3:])
    th = math.sqrt(sum(x * x for x in w))
    R = ml.so3_exp(w)
    K = ml.hat(w)
    K2 = ml.matmul(K, K)
    if th < 1e-8:
        a, b = 0.5, 1.0 / 6
    else:
        a, b = (1 - math.cos(th)) / (th * th), (th - math.sin(th)) / (th ** 3)
    V = ml.add(ml.add(ml.eye(3), ml.scale(K, a)), ml.scale(K2, b))
    return R, ml.matvec(V, v)


def deskew_twist(points, xi, t_ref):
    """p' = Exp((t_i − t_ref)·ξ) p  (với twist không đổi: T(t_ref)⁻¹ T(t_i) = Exp((t_i − t_ref)ξ))."""
    out = []
    for (x, y, z, t, ring) in points:
        R, p = se3_exp(tuple((t - t_ref) * c for c in xi))
        q = g3.vadd(ml.matvec(R, [x, y, z]), p)
        out.append((q[0], q[1], q[2], t, ring))
    return out


def slerp_pose(Ra, pa, ta, Rb, pb, tb, t):
    s = (t - ta) / (tb - ta)
    dR = ml.matmul(ml.transpose(Ra), Rb)
    R = ml.matmul(Ra, ml.so3_exp([s * c for c in ml.so3_log(dR)]))
    p = [(1 - s) * a + s * b for a, b in zip(pa, pb)]
    return R, p


def deskew_interp(points, Ra, pa, ta, Rb, pb, tb, t_ref):
    Rr, pr = slerp_pose(Ra, pa, ta, Rb, pb, tb, t_ref)
    Rrt = ml.transpose(Rr)
    out = []
    for (x, y, z, t, ring) in points:
        Ri, pi = slerp_pose(Ra, pa, ta, Rb, pb, tb, t)
        w = g3.vadd(ml.matvec(Ri, [x, y, z]), pi)                  # khung thế giới
        q = ml.matvec(Rrt, g3.vsub(w, pr))                         # về khung tại t_ref
        out.append((q[0], q[1], q[2], t, ring))
    return out

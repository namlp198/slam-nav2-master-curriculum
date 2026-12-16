"""LAB-02-05: lời giải tham khảo (chỉ xem sau khi bạn đã tự làm)."""
import math

import geo3d as g3
import mini_linalg as ml


def omega_from_rotations(rots):
    """rots = [(t, R)] → [(t_giữa, ω trong khung thân)] với ω = Log(R_kᵀ R_{k+1}) / Δt."""
    out = []
    for (t0, R0), (t1, R1) in zip(rots, rots[1:]):
        w = ml.so3_log(ml.matmul(ml.transpose(R0), R1))
        dt = t1 - t0
        out.append((0.5 * (t0 + t1), tuple(x / dt for x in w)))
    return out


def _interp(series, t):
    """series = [(t, value)] tăng dần, giá trị vô hướng hoặc vector; nội suy tuyến tính. None nếu ngoài miền."""
    lo, hi = 0, len(series) - 1
    if t < series[0][0] or t > series[-1][0]:
        return None
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if series[mid][0] <= t:
            lo = mid
        else:
            hi = mid
    t0, v0 = series[lo]
    t1, v1 = series[hi]
    a = (t - t0) / (t1 - t0)
    if isinstance(v0, (tuple, list)):
        return tuple((1 - a) * x + a * y for x, y in zip(v0, v1))
    return (1 - a) * v0 + a * v1


def _norm(w):
    return math.sqrt(sum(x * x for x in w))


def estimate_time_offset(imu, lidar_omega, max_shift=0.1, step=0.001):
    """t_d sao cho ‖ω_L‖(t) ≈ ‖ω_I‖(t + t_d). Quét lưới rồi nội suy parabol quanh cực tiểu."""
    imu_n = [(t, _norm(w)) for t, w in imu]
    lid_n = [(t, _norm(w)) for t, w in lidar_omega]

    def cost(tau):
        s, n = 0.0, 0
        for t, a in lid_n:
            b = _interp(imu_n, t + tau)
            if b is not None:
                s += (a - b) ** 2
                n += 1
        return s / n if n > 20 else float('inf')

    k_max = int(round(max_shift / step))
    taus = [k * step for k in range(-k_max, k_max + 1)]
    cs = [cost(t) for t in taus]
    i = min(range(len(taus)), key=lambda k: cs[k])
    if 0 < i < len(taus) - 1:
        c0, c1, c2 = cs[i - 1], cs[i], cs[i + 1]
        den = c0 - 2 * c1 + c2
        if den > 0:
            return taus[i] + 0.5 * step * (c0 - c2) / den
    return taus[i]


def excitation(omegas):
    """Trị riêng (giảm dần, chuẩn hóa tổng = 1) của Σ ω ωᵀ."""
    S = [[0.0] * 3 for _ in range(3)]
    for w in omegas:
        for i in range(3):
            for j in range(3):
                S[i][j] += w[i] * w[j]
    tr = S[0][0] + S[1][1] + S[2][2]
    vals, _ = ml.eig_sym(S)
    return [max(v, 0.0) / tr for v in vals]


def has_enough_excitation(omegas, min_ratio=0.05):
    """Cần quay quanh ≥ 2 trục độc lập: λ2/λ1 ≥ min_ratio (và tốt nhất cả λ3)."""
    v = excitation(omegas)
    return v[1] / v[0] >= min_ratio


def estimate_extrinsic_rotation(imu, lidar_omega, t_d):
    imu_w = [(t, w) for t, w in imu]
    A, B = [], []
    for t, wl in lidar_omega:
        wi = _interp(imu_w, t + t_d)
        if wi is not None:
            A.append(list(wl))
            B.append(list(wi))
    if len(A) < 20 or not has_enough_excitation(A):
        raise ValueError('không đủ kích thích quay (cần ≥ 2 trục độc lập)')
    return g3.horn_rotation(A, B)

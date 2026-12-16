"""LAB-01-06 — lời giải tham khảo: ATE, RPE, drift theo quãng đường. Chỉ xem sau khi tự làm.

Quỹ đạo là danh sách tư thế (x, y, θ); ATE/RPE chỉ dùng vị trí (và θ cho RPE).
"""
import math


def align_rigid_2d(est, gt):
    """Phép biến đổi cứng (θ, tx, ty) áp lên est để khớp gt theo bình phương tối thiểu (Kabsch/Umeyama không tỉ lệ)."""
    n = len(est)
    pc = [sum(p[i] for p in est) / n for i in (0, 1)]
    qc = [sum(p[i] for p in gt) / n for i in (0, 1)]
    h11 = h12 = h21 = h22 = 0.0
    for p, q in zip(est, gt):
        px, py, qx, qy = p[0] - pc[0], p[1] - pc[1], q[0] - qc[0], q[1] - qc[1]
        h11 += px * qx
        h12 += px * qy
        h21 += py * qx
        h22 += py * qy
    th = math.atan2(h12 - h21, h11 + h22)
    c, s = math.cos(th), math.sin(th)
    return th, qc[0] - (c * pc[0] - s * pc[1]), qc[1] - (s * pc[0] + c * pc[1])


def apply(T, traj):
    th, tx, ty = T
    c, s = math.cos(th), math.sin(th)
    return [(c * x - s * y + tx, s * x + c * y + ty, a + th) for x, y, a in traj]


def ate_rmse(est, gt, align=True):
    if align:
        est = apply(align_rigid_2d(est, gt), est)
    se = sum((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 for p, q in zip(est, gt))
    return math.sqrt(se / len(gt))


def _rel(a, b):
    c, s = math.cos(a[2]), math.sin(a[2])
    dx, dy = b[0] - a[0], b[1] - a[1]
    return (c * dx + s * dy, -s * dx + c * dy, math.atan2(math.sin(b[2] - a[2]), math.cos(b[2] - a[2])))


def rpe_trans(est, gt, delta=1):
    """RMSE của sai số tịnh tiến của chuyển động tương đối trên cửa sổ `delta` bước (không cần căn chỉnh)."""
    se, cnt = 0.0, 0
    for i in range(len(gt) - delta):
        g = _rel(gt[i], gt[i + delta])
        e = _rel(est[i], est[i + delta])
        c, s = math.cos(g[2]), math.sin(g[2])
        dx, dy = e[0] - g[0], e[1] - g[1]
        se += dx * dx + dy * dy                        # |t_e − t_g| (hai frame cùng gốc tại tư thế i của gt/est)
        cnt += 1
    return math.sqrt(se / cnt)


def path_length(traj):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(traj[:-1], traj[1:]))


def drift_percent(est, gt):
    """Sai số vị trí cuối / quãng đường thật × 100 (cả hai bắt đầu cùng một tư thế)."""
    e = math.hypot(est[-1][0] - gt[-1][0], est[-1][1] - gt[-1][1])
    return 100.0 * e / path_length(gt)


def ate_vs_length(est, gt, windows=4):
    """ATE của các tiền tố quỹ đạo (độ dài tăng dần): [(quãng đường, ATE)], để xem trôi tăng theo quãng đường."""
    out = []
    n = len(gt)
    for w in range(1, windows + 1):
        m = max(3, n * w // windows)
        out.append((path_length(gt[:m]), ate_rmse(est[:m], gt[:m])))
    return out

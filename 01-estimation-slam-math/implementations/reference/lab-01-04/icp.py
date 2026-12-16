"""LAB-01-04 — lời giải tham khảo: Kabsch 2D, ICP point-to-point/point-to-plane, phân tích suy biến. Chỉ xem sau khi tự làm."""
import math

import mini_linalg as la


def apply(T, pts):
    th, tx, ty = T
    c, s = math.cos(th), math.sin(th)
    return [(c * x - s * y + tx, s * x + c * y + ty) for x, y in pts]


def compose(T2, T1):
    """T2 ∘ T1 (áp T1 trước)."""
    c, s = math.cos(T2[0]), math.sin(T2[0])
    return (T2[0] + T1[0], c * T1[1] - s * T1[2] + T2[1], s * T1[1] + c * T1[2] + T2[2])


def kabsch2d(P, Q):
    """Căn chỉnh khi đã biết tương ứng P[i] ↔ Q[i]: trả T=(θ, tx, ty) cực tiểu Σ|R p + t − q|²."""
    n = len(P)
    pc = (sum(p[0] for p in P) / n, sum(p[1] for p in P) / n)
    qc = (sum(q[0] for q in Q) / n, sum(q[1] for q in Q) / n)
    h11 = h12 = h21 = h22 = 0.0
    for p, q in zip(P, Q):
        px, py, qx, qy = p[0] - pc[0], p[1] - pc[1], q[0] - qc[0], q[1] - qc[1]
        h11 += px * qx
        h12 += px * qy
        h21 += py * qx
        h22 += py * qy
    th = math.atan2(h12 - h21, h11 + h22)
    c, s = math.cos(th), math.sin(th)
    return (th, qc[0] - (c * pc[0] - s * pc[1]), qc[1] - (s * pc[0] + c * pc[1]))


def nearest(pts, ref):
    """Chỉ số điểm gần nhất trong ref cho mỗi điểm (vét cạn) và khoảng cách."""
    idx, dist = [], []
    for x, y in pts:
        best, bd = 0, float("inf")
        for j, (u, v) in enumerate(ref):
            d = (x - u) ** 2 + (y - v) ** 2
            if d < bd:
                best, bd = j, d
        idx.append(best)
        dist.append(math.sqrt(bd))
    return idx, dist


def rms(pts, ref):
    _, d = nearest(pts, ref)
    return math.sqrt(sum(x * x for x in d) / len(d))


def icp_p2p(src, dst, init=(0.0, 0.0, 0.0), iters=60, tol=1e-9, max_dist=None):
    """Trả (T, lịch sử RMS). T áp lên src cho ra điểm gần dst."""
    T = init
    hist = []
    for _ in range(iters):
        cur = apply(T, src)
        idx, dist = nearest(cur, dst)
        keep = [i for i, d in enumerate(dist) if max_dist is None or d < max_dist]
        if len(keep) < 3:
            break
        hist.append(math.sqrt(sum(dist[i] ** 2 for i in keep) / len(keep)))
        dT = kabsch2d([cur[i] for i in keep], [dst[idx[i]] for i in keep])
        T = compose(dT, T)
        if abs(dT[0]) + abs(dT[1]) + abs(dT[2]) < tol:
            break
    return T, hist


def estimate_normals(pts, k=6):
    """Pháp tuyến cục bộ bằng PCA trên k lân cận (2D: trục nhỏ nhất của hiệp phương sai 2×2)."""
    out = []
    for i, (x, y) in enumerate(pts):
        d = sorted(range(len(pts)), key=lambda j: (pts[j][0] - x) ** 2 + (pts[j][1] - y) ** 2)[:k]
        mx = sum(pts[j][0] for j in d) / k
        my = sum(pts[j][1] for j in d) / k
        sxx = sum((pts[j][0] - mx) ** 2 for j in d)
        syy = sum((pts[j][1] - my) ** 2 for j in d)
        sxy = sum((pts[j][0] - mx) * (pts[j][1] - my) for j in d)
        ang = 0.5 * math.atan2(2 * sxy, sxx - syy)          # hướng trục chính
        out.append((-math.sin(ang), math.cos(ang)))          # pháp tuyến ⟂ trục chính
    return out


def plane_rows(pts, normals):
    """Hàng a_i = [p×n, nx, ny] của tuyến tính hóa point-to-plane (thứ tự biến: θ, tx, ty)."""
    return [[p[0] * n[1] - p[1] * n[0], n[0], n[1]] for p, n in zip(pts, normals)]


def hessian(pts, normals):
    A = plane_rows(pts, normals)
    return la.matmul(la.transpose(A), A)


def hessian_eigs(pts, normals):
    """Trị riêng (giảm dần) và vector riêng của AᵀA; λ_min nhỏ ⇒ có hướng suy biến."""
    return la.eig_sym(hessian(pts, normals))


def icp_p2l(src, dst, dst_normals, init=(0.0, 0.0, 0.0), iters=40, tol=1e-9, max_dist=None, damping=0.0):
    """Point-to-plane: giải (AᵀA + λI) ξ = Aᵀ b mỗi vòng; ξ = (θ, tx, ty)."""
    T = init
    hist = []
    for _ in range(iters):
        cur = apply(T, src)
        idx, dist = nearest(cur, dst)
        rows, rhs = [], []
        for i, (p, j) in enumerate(zip(cur, idx)):
            if max_dist is not None and dist[i] > max_dist:
                continue
            q, n = dst[j], dst_normals[j]
            rows.append([p[0] * n[1] - p[1] * n[0], n[0], n[1]])
            rhs.append(-((p[0] - q[0]) * n[0] + (p[1] - q[1]) * n[1]))
        if len(rows) < 3:
            break
        hist.append(math.sqrt(sum(r * r for r in rhs) / len(rhs)))
        At = la.transpose(rows)
        H = la.matmul(At, rows)
        for k in range(3):
            H[k][k] += damping
        b = la.matvec(At, rhs)
        xi = la.solve(H, b)
        T = compose((xi[0], xi[1], xi[2]), T)      # tuyến tính hóa góc nhỏ: R ≈ I + [θ]×
        if abs(xi[0]) + abs(xi[1]) + abs(xi[2]) < tol:
            break
    return T, hist

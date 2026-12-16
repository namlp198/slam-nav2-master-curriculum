"""LAB-01-05 — lời giải tham khảo: pose graph SE(2), Gauss–Newton/LM, hàm mất mát robust (IRLS). Chỉ xem sau khi tự làm."""
import math

import mini_linalg as la

wrap = la.wrap


def error(Xi, Xj, Z):
    """Residual dạng g2o EdgeSE2: e = [R_zᵀ (R_iᵀ (t_j − t_i) − t_z), wrap(θ_j − θ_i − θ_z)]."""
    ci, si = math.cos(Xi[2]), math.sin(Xi[2])
    cz, sz = math.cos(Z[2]), math.sin(Z[2])
    dx, dy = Xj[0] - Xi[0], Xj[1] - Xi[1]
    ux, uy = ci * dx + si * dy - Z[0], -si * dx + ci * dy - Z[1]       # R_iᵀ Δt − t_z
    return [cz * ux + sz * uy, -sz * ux + cz * uy, wrap(Xj[2] - Xi[2] - Z[2])]


def jacobians(Xi, Xj, Z):
    """(J_i, J_j): đạo hàm của e theo (x_i, y_i, θ_i) và (x_j, y_j, θ_j), mỗi cái 3×3."""
    ci, si = math.cos(Xi[2]), math.sin(Xi[2])
    cz, sz = math.cos(Z[2]), math.sin(Z[2])
    dx, dy = Xj[0] - Xi[0], Xj[1] - Xi[1]
    RzT = [[cz, sz], [-sz, cz]]
    RiT = [[ci, si], [-si, ci]]
    A = la.matmul(RzT, RiT)                                             # R_zᵀ R_iᵀ
    dRiT_dth_dt = [-si * dx + ci * dy, -ci * dx - si * dy]              # (∂R_iᵀ/∂θ_i) Δt
    col = la.matvec(RzT, dRiT_dth_dt)
    Ji = [[-A[0][0], -A[0][1], col[0]], [-A[1][0], -A[1][1], col[1]], [0.0, 0.0, -1.0]]
    Jj = [[A[0][0], A[0][1], 0.0], [A[1][0], A[1][1], 0.0], [0.0, 0.0, 1.0]]
    return Ji, Jj


def huber_weight(r, k):
    return 1.0 if r <= k else k / r


def cauchy_weight(r, k):
    return 1.0 / (1.0 + (r / k) ** 2)


def whiten(e, sig):
    return [e[0] / sig[0], e[1] / sig[1], e[2] / sig[2]]


def chi2_edges(poses, edges):
    """Giá trị d² = eᵀΩe của mỗi cạnh."""
    out = []
    for ed in edges:
        w = whiten(error(poses[ed["i"]], poses[ed["j"]], ed["z"]), ed["sig"])
        out.append(sum(x * x for x in w))
    return out


def cost(poses, edges, robust=None, k=1.0):
    """Tổng chi phí (bình phương, hoặc Huber/Cauchy nếu robust)."""
    total = 0.0
    for d2 in chi2_edges(poses, edges):
        r = math.sqrt(d2)
        if robust is None:
            total += d2
        elif robust == "huber":
            total += d2 if r <= k else 2 * k * r - k * k
        elif robust == "cauchy":
            total += k * k * math.log(1 + d2 / (k * k))
    return total


def optimize(poses, edges, iters=30, robust=None, k=1.0, lam=1e-6, tol=1e-8):
    """Gauss–Newton (LM nhẹ) với IRLS; neo nút 0 bằng tiên nghiệm mạnh. Trả (poses mới, lịch sử chi phí)."""
    X = [tuple(p) for p in poses]
    n = len(X)
    hist = []
    for _ in range(iters):
        H = la.zeros(3 * n)
        b = [0.0] * (3 * n)
        for ed in edges:
            i, j = ed["i"], ed["j"]
            e = error(X[i], X[j], ed["z"])
            sg = ed["sig"]
            w = whiten(e, sg)
            r = math.sqrt(sum(x * x for x in w))
            wt = 1.0
            if robust == "huber":
                wt = huber_weight(r, k)
            elif robust == "cauchy":
                wt = cauchy_weight(r, k)
            Om = [wt / sg[0] ** 2, wt / sg[1] ** 2, wt / sg[2] ** 2]
            Ji, Jj = jacobians(X[i], X[j], ed["z"])
            for (a, Ja) in ((i, Ji), (j, Jj)):
                # b_a += J_aᵀ Ω e ;  H_ab += J_aᵀ Ω J_b
                for r1 in range(3):
                    b[3 * a + r1] += sum(Ja[m][r1] * Om[m] * e[m] for m in range(3))
                for (c, Jc) in ((i, Ji), (j, Jj)):
                    for r1 in range(3):
                        for c1 in range(3):
                            H[3 * a + r1][3 * c + c1] += sum(Ja[m][r1] * Om[m] * Jc[m][c1] for m in range(3))
        for q in range(3):
            H[q][q] += 1e8                      # neo nút 0 (gauge)
        for q in range(3 * n):
            H[q][q] += lam * (1.0 + H[q][q])    # giảm chấn LM nhẹ
        delta = la.solve(H, [-v for v in b])
        X = [(X[m][0] + delta[3 * m], X[m][1] + delta[3 * m + 1], wrap(X[m][2] + delta[3 * m + 2])) for m in range(n)]
        hist.append(cost(X, edges, robust, k))
        if max(abs(d) for d in delta) < tol:
            break
    return X, hist

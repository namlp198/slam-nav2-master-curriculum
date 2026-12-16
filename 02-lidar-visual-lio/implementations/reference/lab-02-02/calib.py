"""LAB-02-02: lời giải tham khảo (chỉ xem sau khi bạn đã tự làm). Phương pháp Zhang + ước lượng méo tuyến tính."""
import math

import geo3d as g3
import mini_linalg as ml


def project(K, dist, R, t, X):
    fx, fy, cx, cy = K
    p = [sum(R[i][j] * X[j] for j in range(3)) + t[i] for i in range(3)]
    x, y = p[0] / p[2], p[1] / p[2]
    r2 = x * x + y * y
    f = 1 + dist[0] * r2 + dist[1] * r2 * r2
    return (fx * x * f + cx, fy * y * f + cy)


def undistort(K, dist, uv, iters=20):
    fx, fy, cx, cy = K
    xd, yd = (uv[0] - cx) / fx, (uv[1] - cy) / fy
    x, y = xd, yd
    for _ in range(iters):
        r2 = x * x + y * y
        f = 1 + dist[0] * r2 + dist[1] * r2 * r2
        x, y = xd / f, yd / f
    return (fx * x + cx, fy * y + cy)


def _normalize(pts):
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    d = sum(math.hypot(p[0] - mx, p[1] - my) for p in pts) / n
    s = math.sqrt(2) / d if d > 0 else 1.0
    T = [[s, 0, -s * mx], [0, s, -s * my], [0, 0, 1]]
    return [((p[0] - mx) * s, (p[1] - my) * s) for p in pts], T


def homography_dlt(obj, img):
    po, To = _normalize(obj)
    pi, Ti = _normalize(img)
    AtA = [[0.0] * 9 for _ in range(9)]
    for (X, Y), (u, v) in zip(po, pi):
        rows = ([X, Y, 1, 0, 0, 0, -u * X, -u * Y, -u], [0, 0, 0, X, Y, 1, -v * X, -v * Y, -v])
        for r in rows:
            for i in range(9):
                for j in range(9):
                    AtA[i][j] += r[i] * r[j]
    vals, vecs = ml.eig_sym(AtA)
    h = [vecs[i][8] for i in range(9)]                      # trị riêng nhỏ nhất
    Hn = [h[0:3], h[3:6], h[6:9]]
    H = ml.matmul(ml.inv(Ti), ml.matmul(Hn, To))
    s = H[2][2] if abs(H[2][2]) > 1e-12 else 1.0
    return [[x / s for x in r] for r in H]


def _v(H, i, j):
    h = lambda k: (H[0][k], H[1][k], H[2][k])
    a, b = h(i), h(j)
    return [a[0] * b[0], a[0] * b[1] + a[1] * b[0], a[1] * b[1],
            a[2] * b[0] + a[0] * b[2], a[2] * b[1] + a[1] * b[2], a[2] * b[2]]


def intrinsics_from_homographies(Hs):
    """b = (B11, B12, B22, B13, B23, B33); mỗi H cho 2 phương trình; zero-skew (γ = 0)."""
    if len(Hs) < 2:
        raise ValueError('cần ≥ 2 homography')
    V = []
    for H in Hs:
        v12, v11, v22 = _v(H, 0, 1), _v(H, 0, 0), _v(H, 1, 1)
        V.append(v12)
        V.append([a - b for a, b in zip(v11, v22)])
    Vt = ml.transpose(V)
    vals, vecs = ml.eig_sym(ml.matmul(Vt, V))
    b = [vecs[i][5] for i in range(6)]
    if b[0] < 0:
        b = [-x for x in b]
    B11, B12, B22, B13, B23, B33 = b
    den = B11 * B22 - B12 * B12
    if abs(den) < 1e-18 or B11 <= 0:
        raise ValueError('suy biến: các tư thế bảng không đủ đa dạng')
    v0 = (B12 * B13 - B11 * B23) / den
    lam = B33 - (B13 * B13 + v0 * (B12 * B13 - B11 * B23)) / B11
    if lam / B11 <= 0 or lam * B11 / den <= 0:
        raise ValueError('suy biến: không giải được K')
    fx = math.sqrt(lam / B11)
    fy = math.sqrt(lam * B11 / den)
    gamma = -B12 * fx * fx * fy / lam
    cx = gamma * v0 / fy - B13 * fx * fx / lam
    return (fx, fy, cx, v0)


def pose_from_homography(K, H):
    fx, fy, cx, cy = K
    Kinv = [[1 / fx, 0, -cx / fx], [0, 1 / fy, -cy / fy], [0, 0, 1]]
    M = ml.matmul(Kinv, H)
    c = [[M[i][j] for i in range(3)] for j in range(3)]      # cột
    lam = 1.0 / math.sqrt(sum(x * x for x in c[0]))
    r1 = [lam * x for x in c[0]]
    r2 = [lam * x for x in c[1]]
    t = [lam * x for x in c[2]]
    if t[2] < 0:                                              # bảng phải ở trước camera
        r1, r2, t = [-x for x in r1], [-x for x in r2], [-x for x in t]
    r3 = [r1[1] * r2[2] - r1[2] * r2[1], r1[2] * r2[0] - r1[0] * r2[2], r1[0] * r2[1] - r1[1] * r2[0]]
    R = g3.horn_rotation([[1, 0, 0], [0, 1, 0], [0, 0, 1]], [r1, r2, r3])     # xấp xỉ quay gần nhất
    return R, t


def estimate_distortion(K, poses, views):
    """Zhang mục 3.3: (u − u0)(k1 r² + k2 r⁴) = u_d − u (và tương tự v) → bình phương tối thiểu tuyến tính."""
    fx, fy, cx, cy = K
    A, b = [], []
    for (R, t), vw in zip(poses, views):
        for (X, Y), (ud, vd) in zip(vw['obj'], vw['img']):
            u, v = project(K, (0.0, 0.0), R, t, (X, Y, 0.0))
            p = [sum(R[i][j] * (X, Y, 0.0)[j] for j in range(3)) + t[i] for i in range(3)]
            x, y = p[0] / p[2], p[1] / p[2]
            r2 = x * x + y * y
            A.append([(u - cx) * r2, (u - cx) * r2 * r2])
            b.append(ud - u)
            A.append([(v - cy) * r2, (v - cy) * r2 * r2])
            b.append(vd - v)
    At = ml.transpose(A)
    sol = ml.solve(ml.matmul(At, A), ml.matvec(At, b))
    return (sol[0], sol[1])


def reprojection_rms(K, dist, views, poses):
    s, n = 0.0, 0
    for (R, t), vw in zip(poses, views):
        for (X, Y), (u, v) in zip(vw['obj'], vw['img']):
            pu, pv = project(K, dist, R, t, (X, Y, 0.0))
            s += (pu - u) ** 2 + (pv - v) ** 2
            n += 1
    return math.sqrt(s / n)


def _poses_for(K, dist, views):
    poses = []
    for vw in views:
        img = [undistort(K, dist, p) for p in vw['img']]
        poses.append(pose_from_homography(K, homography_dlt(vw['obj'], img)))
    return poses


def _residuals(theta, views):
    K, dist = tuple(theta[:4]), tuple(theta[4:])
    poses = _poses_for(K, dist, views)
    res = []
    for (R, t), vw in zip(poses, views):
        for (X, Y), (u, v) in zip(vw['obj'], vw['img']):
            pu, pv = project(K, dist, R, t, (X, Y, 0.0))
            res += [pu - u, pv - v]
    return res


def calibrate(views, iters=15):
    """Khởi tạo bằng nghiệm đóng Zhang (không méo), rồi Levenberg–Marquardt trên (fx, fy, cx, cy, k1, k2);
    tư thế mỗi ảnh được suy ra lại từ homography sau khi bỏ méo (variable projection). Jacobian số."""
    Hs = [homography_dlt(vw['obj'], vw['img']) for vw in views]
    theta = list(intrinsics_from_homographies(Hs)) + [0.0, 0.0]
    steps = [1e-2, 1e-2, 1e-2, 1e-2, 1e-4, 1e-4]
    lam = 1e-3
    r = _residuals(theta, views)
    cost = sum(x * x for x in r)
    for _ in range(iters):
        J = []
        for k in range(6):
            th = list(theta)
            th[k] += steps[k]
            rk = _residuals(th, views)
            J.append([(a - b) / steps[k] for a, b in zip(rk, r)])
        H = [[sum(a * b for a, b in zip(J[i], J[j])) for j in range(6)] for i in range(6)]
        g = [sum(a * b for a, b in zip(J[i], r)) for i in range(6)]
        improved = False
        for _try in range(8):
            Hd = [[H[i][j] + (lam * H[i][i] if i == j else 0.0) for j in range(6)] for i in range(6)]
            d = ml.solve(Hd, [-x for x in g])
            th = [a + b for a, b in zip(theta, d)]
            try:
                rn = _residuals(th, views)
            except (ValueError, ZeroDivisionError):
                lam *= 10
                continue
            cn = sum(x * x for x in rn)
            if cn < cost:
                theta, r, cost, lam, improved = th, rn, cn, lam / 3, True
                break
            lam *= 10
        if not improved or max(abs(x) for x in d) < 1e-9:
            break
    K, dist = tuple(theta[:4]), tuple(theta[4:])
    poses = _poses_for(K, dist, views)
    return {'K': K, 'dist': dist, 'poses': poses, 'rms': reprojection_rms(K, dist, views, poses)}


def heldout_rms(K, dist, views):
    poses = _poses_for(K, dist, views)
    return reprojection_rms(K, dist, views, poses)

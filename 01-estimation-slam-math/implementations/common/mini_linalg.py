"""mini_linalg — đại số tuyến tính nhỏ chỉ dùng thư viện chuẩn (list of lists).

Dành cho lab M01 để test chạy được mà không cần numpy. Bạn được phép dùng numpy trong lời giải
của mình; hàm của bạn vẫn phải nhận/trả list/tuple thuần (test chuyển bằng float()).
Ma trận là list các hàng; vector là list.
"""
import math


def zeros(n, m=None):
    m = n if m is None else m
    return [[0.0] * m for _ in range(n)]


def eye(n):
    a = zeros(n)
    for i in range(n):
        a[i][i] = 1.0
    return a


def transpose(a):
    return [list(r) for r in zip(*a)]


def matmul(a, b):
    bt = transpose(b)
    return [[sum(x * y for x, y in zip(r, c)) for c in bt] for r in a]


def matvec(a, v):
    return [sum(x * y for x, y in zip(r, v)) for r in a]


def add(a, b):
    return [[x + y for x, y in zip(r, s)] for r, s in zip(a, b)]


def sub(a, b):
    return [[x - y for x, y in zip(r, s)] for r, s in zip(a, b)]


def scale(a, k):
    return [[k * x for x in r] for r in a]


def sym(a):
    """Đối xứng hóa (A + Aᵀ)/2."""
    n = len(a)
    return [[0.5 * (a[i][j] + a[j][i]) for j in range(n)] for i in range(n)]


def solve(a, b):
    """Giải A x = b (b là vector hoặc ma trận cột) bằng khử Gauss có xoay."""
    n = len(a)
    vec = not isinstance(b[0], (list, tuple))
    bb = [[x] for x in b] if vec else [list(r) for r in b]
    m = [list(a[i]) + bb[i] for i in range(n)]
    k = len(bb[0])
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        if abs(m[p][c]) < 1e-14:
            raise ValueError("ma trận suy biến")
        m[c], m[p] = m[p], m[c]
        piv = m[c][c]
        for r in range(c + 1, n):
            f = m[r][c] / piv
            if f:
                for j in range(c, n + k):
                    m[r][j] -= f * m[c][j]
    x = [[0.0] * k for _ in range(n)]
    for i in range(n - 1, -1, -1):
        for j in range(k):
            s = m[i][n + j] - sum(m[i][t] * x[t][j] for t in range(i + 1, n))
            x[i][j] = s / m[i][i]
    return [r[0] for r in x] if vec else x


def inv(a):
    return solve(a, eye(len(a)))


def cholesky_ok(a):
    """True nếu A (đối xứng) xác định dương (thử phân rã Cholesky)."""
    n = len(a)
    l = zeros(n)
    for i in range(n):
        for j in range(i + 1):
            s = a[i][j] - sum(l[i][k] * l[j][k] for k in range(j))
            if i == j:
                if s <= 0:
                    return False
                l[i][j] = math.sqrt(s)
            else:
                l[i][j] = s / l[j][j]
    return True


def eig_sym(a, tol=1e-12, max_sweeps=60):
    """Trị riêng/vector riêng của ma trận đối xứng (Jacobi). Trả (trị riêng giảm dần, vector cột)."""
    n = len(a)
    a = [list(r) for r in a]
    v = eye(n)
    for _ in range(max_sweeps):
        off = sum(a[i][j] ** 2 for i in range(n) for j in range(n) if i != j)
        if off < tol:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(a[p][q]) < 1e-300:
                    continue
                th = 0.5 * math.atan2(2 * a[p][q], a[q][q] - a[p][p])
                c, s = math.cos(th), math.sin(th)
                for k in range(n):
                    akp, akq = a[k][p], a[k][q]
                    a[k][p], a[k][q] = c * akp - s * akq, s * akp + c * akq
                for k in range(n):
                    apk, aqk = a[p][k], a[q][k]
                    a[p][k], a[q][k] = c * apk - s * aqk, s * apk + c * aqk
                for k in range(n):
                    vkp, vkq = v[k][p], v[k][q]
                    v[k][p], v[k][q] = c * vkp - s * vkq, s * vkp + c * vkq
    idx = sorted(range(n), key=lambda i: -a[i][i])
    vals = [a[i][i] for i in idx]
    vecs = [[v[r][i] for i in idx] for r in range(n)]
    return vals, vecs


def wrap(a):
    """Đưa góc về (−π, π]."""
    a = math.fmod(a + math.pi, 2 * math.pi)
    if a <= 0:
        a += 2 * math.pi
    return a - math.pi


# ---- hình học 3D tối thiểu (dùng cho lab 01-07) ----
def hat(w):
    return [[0.0, -w[2], w[1]], [w[2], 0.0, -w[0]], [-w[1], w[0], 0.0]]


def so3_exp(w):
    th = math.sqrt(sum(x * x for x in w))
    k = hat(w)
    k2 = matmul(k, k)
    if th < 1e-8:
        a, b = 1.0 - th * th / 6, 0.5 - th * th / 24
    else:
        a, b = math.sin(th) / th, (1 - math.cos(th)) / (th * th)
    return add(add(eye(3), scale(k, a)), scale(k2, b))


def so3_log(r):
    c = max(-1.0, min(1.0, (r[0][0] + r[1][1] + r[2][2] - 1) / 2))
    th = math.acos(c)
    v = [r[2][1] - r[1][2], r[0][2] - r[2][0], r[1][0] - r[0][1]]
    if th < 1e-8:
        return [0.5 * x for x in v]
    if math.pi - th < 1e-5:  # gần π: lấy trục từ phần đối xứng
        d = [r[i][i] for i in range(3)]
        i = max(range(3), key=lambda k: d[k])
        ax = [(r[i][j] + (1.0 if i == j else 0.0)) / 2 for j in range(3)]
        n = math.sqrt(sum(x * x for x in ax))
        ax = [x / n for x in ax]
        if sum(a * b for a, b in zip(ax, v)) < 0:
            ax = [-x for x in ax]
        return [th * x for x in ax]
    return [th / (2 * math.sin(th)) * x for x in v]


def so3_right_jacobian(w):
    th = math.sqrt(sum(x * x for x in w))
    k = hat(w)
    k2 = matmul(k, k)
    if th < 1e-6:
        a, b = 0.5, 1.0 / 6
    else:
        a, b = (1 - math.cos(th)) / (th * th), (th - math.sin(th)) / (th ** 3)
    return add(add(eye(3), scale(k, -a)), scale(k2, b))

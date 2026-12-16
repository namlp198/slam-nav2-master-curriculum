"""Dữ liệu tổng hợp cho LAB-01-04 (hạ tầng cho sẵn): các cảnh 2D là đường gấp khúc, lấy mẫu điểm theo độ dài cung."""
import math
import random

L_ROOM = [(0, 0), (6, 0), (6, 2), (3, 2), (3, 4), (0, 4), (0, 0)]       # phòng hình chữ L (bất đối xứng)
CORRIDOR_A = [(-10, 1), (10, 1)]                                      # hai tường song song
CORRIDOR_B = [(-10, -1), (10, -1)]


def sample_polyline(vertices, n, rng, noise=0.0):
    segs = []
    total = 0.0
    for a, b in zip(vertices[:-1], vertices[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        segs.append((a, b, l))
        total += l
    pts = []
    for _ in range(n):
        s = rng.uniform(0, total)
        for a, b, l in segs:
            if s <= l:
                u = s / l
                pts.append((a[0] + u * (b[0] - a[0]) + rng.gauss(0, noise),
                            a[1] + u * (b[1] - a[1]) + rng.gauss(0, noise)))
                break
            s -= l
    return pts


def transform(pts, T):
    th, tx, ty = T
    c, s = math.cos(th), math.sin(th)
    return [(c * x - s * y + tx, s * x + c * y + ty) for x, y in pts]


def make_pair(vertices, T_true, n=300, noise=0.005, seed=0):
    """Trả (src, dst): dst lấy mẫu độc lập trên cảnh; src = T_true⁻¹(dst') từ một lần lấy mẫu khác,
    nên không có tương ứng điểm–điểm chính xác (giống scan thật). Ta cần T sao cho T(src) ≈ dst."""
    rng = random.Random(seed)
    dst = sample_polyline(vertices, n, rng, noise)
    other = sample_polyline(vertices, n, rng, noise)
    th, tx, ty = T_true
    c, s = math.cos(th), math.sin(th)
    # src = T_true⁻¹ (other): R⁻¹ (p − t)
    src = [(c * (x - tx) + s * (y - ty), -s * (x - tx) + c * (y - ty)) for x, y in other]
    return src, dst


def compose_error(T_est, T_true):
    """(sai số tịnh tiến, sai số góc) giữa hai phép biến đổi (θ, tx, ty)."""
    dth = math.atan2(math.sin(T_est[0] - T_true[0]), math.cos(T_est[0] - T_true[0]))
    return math.hypot(T_est[1] - T_true[1], T_est[2] - T_true[2]), abs(dth)

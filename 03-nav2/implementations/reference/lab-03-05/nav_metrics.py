"""LAB-03-05 — tham khảo: Pure Pursuit và các chỉ số đường đi (chỉ thư viện chuẩn)."""
import math


def pp_lookahead(v, t_l, l_min, l_max):
    return max(l_min, min(l_max, t_l * abs(v)))


def _closest_index(path, pose):
    x, y = pose[0], pose[1]
    return min(range(len(path)), key=lambda i: (path[i][0] - x) ** 2 + (path[i][1] - y) ** 2)


def lookahead_point(path, pose, L):
    """Điểm đầu tiên sau điểm gần nhất cách robot >= L (nội suy trên đoạn); hết đường → điểm cuối."""
    x, y = pose[0], pose[1]
    i0 = _closest_index(path, pose)
    for i in range(i0, len(path) - 1):
        a, b = path[i], path[i + 1]
        da = math.hypot(a[0] - x, a[1] - y)
        db = math.hypot(b[0] - x, b[1] - y)
        if da < L <= db:
            # tìm t ∈ (0,1] sao cho |a + t(b-a) - p| = L (nghiệm bậc hai)
            dx, dy = b[0] - a[0], b[1] - a[1]
            fx, fy = a[0] - x, a[1] - y
            A = dx * dx + dy * dy
            Bq = 2 * (fx * dx + fy * dy)
            C = fx * fx + fy * fy - L * L
            disc = max(0.0, Bq * Bq - 4 * A * C)
            t = (-Bq + math.sqrt(disc)) / (2 * A)
            t = max(0.0, min(1.0, t))
            return (a[0] + t * dx, a[1] + t * dy)
    return path[-1]


def pp_curvature(pose, target):
    """κ = 2·y_L / L² trong khung robot (y_L: độ lệch ngang của điểm mục tiêu)."""
    x, y, yaw = pose
    dx, dy = target[0] - x, target[1] - y
    c, s = math.cos(yaw), math.sin(yaw)
    yl = -s * dx + c * dy
    l2 = dx * dx + dy * dy
    return 0.0 if l2 < 1e-12 else 2.0 * yl / l2


def path_length(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def max_curvature(pts):
    """Độ cong Menger lớn nhất trên ba điểm liên tiếp (bỏ điểm trùng)."""
    best = 0.0
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        ab = math.hypot(b[0] - a[0], b[1] - a[1])
        bc = math.hypot(c[0] - b[0], c[1] - b[1])
        ca = math.hypot(a[0] - c[0], a[1] - c[1])
        if min(ab, bc, ca) < 1e-9:
            continue
        area2 = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
        best = max(best, 2.0 * area2 / (ab * bc * ca))
    return best


def _seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def cross_track(points, path):
    """Khoảng cách (≥ 0) từ mỗi điểm quỹ đạo tới đường gần nhất."""
    return [min(_seg_dist(p, a, b) for a, b in zip(path, path[1:])) for p in points]


def rms(xs):
    return math.sqrt(sum(x * x for x in xs) / len(xs)) if xs else 0.0


def min_clearance(points, obstacles, robot_radius):
    """Khoảng cách tối thiểu từ mép robot tròn tới vật cản (âm nếu chạm)."""
    return min(math.hypot(p[0] - o[0], p[1] - o[1]) for p in points for o in obstacles) - robot_radius


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (c - h) / d), min(1.0, (c + h) / d)


def percentile(xs, p):
    s = sorted(xs)
    if len(s) == 1:
        return s[0]
    r = p / 100.0 * (len(s) - 1)
    lo = int(math.floor(r))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (r - lo)


def summarize_runs(runs):
    """runs: list dict {success: bool, time: float, length: float, e_rms: float}.
    Trả dict n, successes, rate, ci_low, ci_high, time_p50, time_p95, length_p50, e_rms_p50 (chỉ trên lần thành công)."""
    n = len(runs)
    ok = [r for r in runs if r["success"]]
    lo, hi = wilson(len(ok), n)
    out = {"n": n, "successes": len(ok), "rate": len(ok) / n, "ci_low": lo, "ci_high": hi}
    if ok:
        out["time_p50"] = percentile([r["time"] for r in ok], 50)
        out["time_p95"] = percentile([r["time"] for r in ok], 95)
        out["length_p50"] = percentile([r["length"] for r in ok], 50)
        out["e_rms_p50"] = percentile([r["e_rms"] for r in ok], 50)
    return out

"""LAB-04-09 — tham khảo: geo-reference bản đồ (đồng dạng 2D), kiểm tra nhất quán, máy trạng thái chuyển giao trong/ngoài nhà."""
import math


def fit_similarity_2d(src, dst):
    """Umeyama 2D: dst ≈ s·R(yaw)·src + t. Trả (s, yaw, tx, ty)."""
    n = len(src)
    cs = (sum(p[0] for p in src) / n, sum(p[1] for p in src) / n)
    cd = (sum(p[0] for p in dst) / n, sum(p[1] for p in dst) / n)
    a = b = var = 0.0
    for s, d in zip(src, dst):
        sx, sy, dx, dy = s[0] - cs[0], s[1] - cs[1], d[0] - cd[0], d[1] - cd[1]
        b += sx * dx + sy * dy
        a += sx * dy - sy * dx
        var += sx * sx + sy * sy
    yaw = math.atan2(a, b)
    s = math.hypot(a, b) / var
    c, sn = math.cos(yaw), math.sin(yaw)
    return s, yaw, cd[0] - s * (c * cs[0] - sn * cs[1]), cd[1] - s * (sn * cs[0] + c * cs[1])


def apply_similarity(T, p):
    s, yaw, tx, ty = T
    c, sn = math.cos(yaw), math.sin(yaw)
    return (s * (c * p[0] - sn * p[1]) + tx, s * (sn * p[0] + c * p[1]) + ty)


def residuals(T, src, dst):
    return [math.dist(apply_similarity(T, a), b) for a, b in zip(src, dst)]


def consistency_d2(pa, cov_a, pb, cov_b):
    """Mahalanobis² 2D giữa hai vị trí độc lập: ΔᵀSΔ⁻¹Δ, S = Ca + Cb (ma trận 2×2)."""
    dx, dy = pa[0] - pb[0], pa[1] - pb[1]
    s00, s01, s11 = cov_a[0][0] + cov_b[0][0], cov_a[0][1] + cov_b[0][1], cov_a[1][1] + cov_b[1][1]
    det = s00 * s11 - s01 * s01
    return (s11 * dx * dx - 2 * s01 * dx * dy + s00 * dy * dy) / det


def point_in_polygon(p, poly):
    x, y = p
    inside = False
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


OUTDOOR, TRANSITION, INDOOR = "OUTDOOR_GNSS", "TRANSITION", "INDOOR_MAP"


class Handover:
    """Chuyển giao có kiểm tra nhất quán: vào vùng đệm → TRANSITION; chỉ sang đích khi `n_ok` lần liên tiếp nhất quán
    (d² < gate). Quá `timeout` giây mà không nhất quán → giữ nguồn cũ và đặt cờ `blocked`."""

    def __init__(self, zone, gate=9.21, n_ok=5, timeout=10.0):
        self.zone, self.gate, self.n_ok, self.timeout = zone, gate, n_ok, timeout
        self.state, self.ok_count, self.t_enter, self.blocked, self.origin = OUTDOOR, 0, None, False, OUTDOOR
        self.t_block = None

    def update(self, t, pos, d2):
        inside = point_in_polygon(pos, self.zone)
        if self.state in (OUTDOOR, INDOOR):
            target_zone = (self.state == OUTDOOR and inside) or (self.state == INDOOR and not inside)
            retry_ok = self.t_block is None or t - self.t_block >= self.timeout     # sau khi bị chặn, đợi một khoảng rồi mới thử lại
            if target_zone and retry_ok:
                self.origin, self.state, self.t_enter, self.ok_count, self.blocked = self.state, TRANSITION, t, 0, False
            return self.state
        # TRANSITION
        self.ok_count = self.ok_count + 1 if d2 < self.gate else 0
        goal = INDOOR if self.origin == OUTDOOR else OUTDOOR
        wants = inside if goal == INDOOR else not inside
        if not wants and self.ok_count == 0 and t - self.t_enter > self.timeout:       # đã quay lại: hủy
            self.state = self.origin
        elif self.ok_count >= self.n_ok and wants:
            self.state, self.blocked, self.t_block = goal, False, None
        elif t - self.t_enter > self.timeout:
            self.state, self.blocked, self.t_block = self.origin, True, t
        return self.state

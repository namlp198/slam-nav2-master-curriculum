"""LAB-04-05 — tham khảo: ước lượng biến đổi map→odom từ cặp (odom, GNSS) và chính sách xử lý nhảy."""
import math


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def fit_rigid_2d(src, dst):
    """Tìm (yaw, tx, ty) sao cho dst ≈ R(yaw)·src + t (bình phương tối thiểu, dạng đóng)."""
    n = len(src)
    cs = (sum(p[0] for p in src) / n, sum(p[1] for p in src) / n)
    cd = (sum(p[0] for p in dst) / n, sum(p[1] for p in dst) / n)
    a = b = 0.0
    for s, d in zip(src, dst):
        sx, sy, dx, dy = s[0] - cs[0], s[1] - cs[1], d[0] - cd[0], d[1] - cd[1]
        b += sx * dx + sy * dy
        a += sx * dy - sy * dx
    yaw = math.atan2(a, b)
    c, s_ = math.cos(yaw), math.sin(yaw)
    return yaw, cd[0] - (c * cs[0] - s_ * cs[1]), cd[1] - (s_ * cs[0] + c * cs[1])


def apply_transform(T, pose):
    """T = (yaw, tx, ty) áp lên tư thế (x, y, yaw) trong odom → tư thế trong map."""
    c, s = math.cos(T[0]), math.sin(T[0])
    return (c * pose[0] - s * pose[1] + T[1], s * pose[0] + c * pose[1] + T[2], wrap(pose[2] + T[0]))


def baseline(points):
    """Độ trải lớn nhất giữa hai điểm bất kỳ (m)."""
    return max((math.hypot(a[0] - b[0], a[1] - b[1]) for a in points for b in points), default=0.0)


def transform_jump(T1, T2):
    """(độ dịch m, độ lệch yaw rad) giữa hai biến đổi, đo tại gốc."""
    return math.hypot(T1[1] - T2[1], T1[2] - T2[2]), abs(wrap(T1[0] - T2[0]))


class MapOdomFilter:
    def __init__(self, window=30, policy="immediate", max_lin_rate=0.1, max_ang_rate=0.02, stationary_speed=0.05,
                 min_baseline=2.0):
        """policy: 'immediate' | 'smooth' (giới hạn tốc độ đổi) | 'when_stationary' (chỉ áp dụng khi đứng yên)."""
        self.window, self.policy = window, policy
        self.max_lin, self.max_ang, self.v_stat, self.min_base = max_lin_rate, max_ang_rate, stationary_speed, min_baseline
        self.pairs = []
        self.T = (0.0, 0.0, 0.0)
        self.t_last = None
        self.has_fix = False

    def add_pair(self, odom_xy, gnss_xy):
        self.pairs.append((odom_xy, gnss_xy))
        if len(self.pairs) > self.window:
            self.pairs.pop(0)

    def target(self):
        if len(self.pairs) < 3 or baseline([p[0] for p in self.pairs]) < self.min_base:
            return None
        return fit_rigid_2d([p[0] for p in self.pairs], [p[1] for p in self.pairs])

    def step(self, t, speed=0.0):
        dt = 0.0 if self.t_last is None else t - self.t_last
        self.t_last = t
        tg = self.target()
        if tg is None:
            return self.T
        if not self.has_fix or self.policy == "immediate":
            self.T, self.has_fix = tg, True
        elif self.policy == "when_stationary":
            if speed <= self.v_stat:
                self.T = tg
        elif self.policy == "smooth":
            dx, dy, dyaw = tg[1] - self.T[1], tg[2] - self.T[2], wrap(tg[0] - self.T[0])
            dist = math.hypot(dx, dy)
            k = 1.0 if dist <= self.max_lin * dt or dist == 0 else self.max_lin * dt / dist
            ya = max(-self.max_ang * dt, min(self.max_ang * dt, dyaw))
            self.T = (wrap(self.T[0] + ya), self.T[1] + k * dx, self.T[2] + k * dy)
        return self.T

    def map_pose(self, odom_pose):
        return apply_transform(self.T, odom_pose)

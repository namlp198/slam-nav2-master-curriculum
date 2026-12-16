"""LAB-04-03 — tham khảo: định vị Monte Carlo (likelihood field đơn giản bằng ray casting) trên bản đồ đoạn thẳng."""
import math
import random

from sim_world import BEAMS, ray_segment, WALLS


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def expected_scan(pose, walls=WALLS, max_range=15.0):
    out = []
    for a in BEAMS:
        th = pose[2] + a
        best = max_range
        for s in walls:
            t = ray_segment(pose[0], pose[1], math.cos(th), math.sin(th), s[0], s[1])
            if t is not None and t < best:
                best = t
        out.append(best)
    return out


def scan_likelihood(measured, expected, sigma=0.3, z_rand=0.05, max_range=15.0):
    """Tích theo tia của (1−z_rand)·N(r; r̂, σ) + z_rand/max_range (log-tổng để ổn định)."""
    ll = 0.0
    for m, e in zip(measured, expected):
        p = (1 - z_rand) * math.exp(-0.5 * ((m - e) / sigma) ** 2) / (sigma * math.sqrt(2 * math.pi)) + z_rand / max_range
        ll += math.log(p)
    return ll


def systematic_resample(weights, rng):
    """Trả chỉ số được chọn (lấy mẫu có hệ thống, một số ngẫu nhiên)."""
    n = len(weights)
    s = sum(weights)
    u = rng.random() / n
    out, c, i = [], weights[0] / s, 0
    for j in range(n):
        while u + j / n > c:
            i += 1
            c += weights[i] / s
        out.append(i)
    return out


def n_eff(weights):
    s = sum(weights)
    return s * s / sum(w * w for w in weights)


class MCL:
    def __init__(self, n, rng=None, walls=WALLS):
        self.n, self.rng, self.walls = n, rng or random.Random(0), walls
        self.p = []
        self.w = []

    def init_gaussian(self, pose, sx, sth):
        self.p = [(self.rng.gauss(pose[0], sx), self.rng.gauss(pose[1], sx), wrap(self.rng.gauss(pose[2], sth))) for _ in range(self.n)]
        self.w = [1.0 / self.n] * self.n

    def init_uniform(self, xmin, xmax, ymin, ymax):
        self.p = [(self.rng.uniform(xmin, xmax), self.rng.uniform(ymin, ymax), self.rng.uniform(-math.pi, math.pi)) for _ in range(self.n)]
        self.w = [1.0 / self.n] * self.n

    def predict(self, rot1, trans, rot2, a=(0.02, 0.02, 0.02, 0.02)):
        """Mô hình odometry xoay–tịnh tiến–xoay với nhiễu a1..a4 (kiểu AMCL)."""
        out = []
        for (x, y, th) in self.p:
            r1 = rot1 - self.rng.gauss(0, math.sqrt(a[0] * rot1 ** 2 + a[1] * trans ** 2))
            tr = trans - self.rng.gauss(0, math.sqrt(a[2] * trans ** 2 + a[3] * (rot1 ** 2 + rot2 ** 2)))
            r2 = rot2 - self.rng.gauss(0, math.sqrt(a[0] * rot2 ** 2 + a[1] * trans ** 2))
            out.append((x + tr * math.cos(th + r1), y + tr * math.sin(th + r1), wrap(th + r1 + r2)))
        self.p = out

    def weight(self, measured, sigma=0.3, temper=0.5):
        """temper < 1 làm phẳng log-likelihood (các tia không độc lập): tránh suy biến hạt sau một bước."""
        lls = [temper * scan_likelihood(measured, expected_scan(q, self.walls), sigma) for q in self.p]
        m = max(lls)
        w = [math.exp(l - m) * wi for l, wi in zip(lls, self.w)]
        s = sum(w)
        self.w = [x / s for x in w]

    def resample(self, thresh=0.5):
        if n_eff(self.w) < thresh * self.n:
            idx = systematic_resample(self.w, self.rng)
            self.p = [self.p[i] for i in idx]
            self.w = [1.0 / self.n] * self.n
            return True
        return False

    def estimate(self):
        sw = sum(self.w)
        x = sum(w * q[0] for w, q in zip(self.w, self.p)) / sw
        y = sum(w * q[1] for w, q in zip(self.w, self.p)) / sw
        c = sum(w * math.cos(q[2]) for w, q in zip(self.w, self.p))
        s = sum(w * math.sin(q[2]) for w, q in zip(self.w, self.p))
        return (x, y, math.atan2(s, c))

    def spread(self):
        """(σ vị trí, σ yaw vòng) quanh ước lượng."""
        ex, ey, eth = self.estimate()
        sw = sum(self.w)
        sp = math.sqrt(sum(w * ((q[0] - ex) ** 2 + (q[1] - ey) ** 2) for w, q in zip(self.w, self.p)) / sw)
        sy = math.sqrt(sum(w * wrap(q[2] - eth) ** 2 for w, q in zip(self.w, self.p)) / sw)
        return sp, sy

    def converged(self, pos_tol=0.2, yaw_tol=0.15):
        sp, sy = self.spread()
        return sp < pos_tol and sy < yaw_tol

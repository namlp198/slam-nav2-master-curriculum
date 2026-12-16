"""LAB-05-01 — theo dõi chướng ngại động, TTC, quãng dừng, giới hạn tốc độ (lời giải tham khảo)."""
import math


def cluster(points, eps, min_size=1):
    """Gom cụm liên kết đơn (BFS). Trả [((cx, cy), n)]."""
    n = len(points)
    seen = [False] * n
    out = []
    e2 = eps * eps
    for i in range(n):
        if seen[i]:
            continue
        seen[i] = True
        comp = [i]
        stack = [i]
        while stack:
            a = stack.pop()
            for b in range(n):
                if not seen[b] and (points[a][0] - points[b][0]) ** 2 + (points[a][1] - points[b][1]) ** 2 <= e2:
                    seen[b] = True
                    comp.append(b)
                    stack.append(b)
        if len(comp) >= min_size:
            cx = sum(points[k][0] for k in comp) / len(comp)
            cy = sum(points[k][1] for k in comp) / len(comp)
            out.append(((cx, cy), len(comp)))
    return out


class Track:
    def __init__(self, tid, x, y):
        self.id = tid
        self.x, self.y = x, y
        self.vx = self.vy = 0.0
        self.missed = 0
        self.age = 1

    def predict(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt

    def predict_at(self, horizon):
        return self.x + self.vx * horizon, self.y + self.vy * horizon

    def update(self, z, dt, alpha, beta):
        rx, ry = z[0] - self.x, z[1] - self.y
        self.x += alpha * rx
        self.y += alpha * ry
        if dt > 0:
            self.vx += beta * rx / dt
            self.vy += beta * ry / dt
        self.missed = 0
        self.age += 1


class Tracker:
    def __init__(self, gate=1.0, alpha=0.5, beta=0.3, max_missed=3):
        self.gate, self.alpha, self.beta, self.max_missed = gate, alpha, beta, max_missed
        self.tracks = []
        self._next = 1

    def step(self, dets, dt):
        for t in self.tracks:
            t.predict(dt)
        pairs = []
        for i, t in enumerate(self.tracks):
            for j, d in enumerate(dets):
                dist = math.hypot(t.x - d[0], t.y - d[1])
                if dist <= self.gate:
                    pairs.append((dist, i, j))
        pairs.sort()
        used_t, used_d = set(), set()
        for dist, i, j in pairs:
            if i in used_t or j in used_d:
                continue
            used_t.add(i)
            used_d.add(j)
            self.tracks[i].update(dets[j], dt, self.alpha, self.beta)
        for i, t in enumerate(self.tracks):
            if i not in used_t:
                t.missed += 1
        for j, d in enumerate(dets):
            if j not in used_d:
                self.tracks.append(Track(self._next, d[0], d[1]))
                self._next += 1
        self.tracks = [t for t in self.tracks if t.missed <= self.max_missed]
        return self.tracks


def ttc(p_rel, v_rel, radius):
    """Thời gian tới va chạm của hai đĩa (bán kính tổng `radius`), vận tốc không đổi.
    p_rel = vị trí chướng ngại − robot; v_rel = vận tốc chướng ngại − robot."""
    px, py = p_rel
    vx, vy = v_rel
    c = px * px + py * py - radius * radius
    if c <= 0:
        return 0.0
    a = vx * vx + vy * vy
    if a < 1e-12:
        return math.inf
    b = 2 * (px * vx + py * vy)
    disc = b * b - 4 * a * c
    if disc < 0:
        return math.inf
    t = (-b - math.sqrt(disc)) / (2 * a)
    return t if t >= 0 else math.inf


def stopping_distance(v, latency, a):
    return v * latency + v * v / (2 * a)


def speed_limit(d_free, latency, a, margin=0.0):
    d = d_free - margin
    if d <= 0:
        return 0.0
    return a * (-latency + math.sqrt(latency * latency + 2 * d / a))

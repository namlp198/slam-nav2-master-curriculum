"""LAB-03-07 — tham khảo: Collision Monitor tối giản và tính vùng an toàn (chỉ thư viện chuẩn)."""
import math


def stop_distance(v, tau, d):
    """s_stop = v·τ + v²/(2d)."""
    return abs(v) * tau + v * v / (2.0 * d)


def latency_budget(components):
    """Tổng độ trễ xấu nhất; `components` là dict hoặc danh sách số (giây)."""
    vals = components.values() if isinstance(components, dict) else components
    return sum(vals)


def point_in_polygon(p, poly):
    x, y = p
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def scan_to_points(ranges, angle_min, angle_inc, rmin=0.05, rmax=30.0):
    pts = []
    for i, r in enumerate(ranges):
        if r is None or not math.isfinite(r) or r < rmin or r > rmax:
            continue
        a = angle_min + i * angle_inc
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def design_zones(v_max, tau, d, front, rear, half_width, margin=0.1, slow_extra=0.5):
    """Hai vùng chữ nhật trong khung base_link: dừng và giảm tốc. Trả {'stop': poly, 'slow': poly, 's_stop': float}."""
    s = stop_distance(v_max, tau, d)
    xf = front + s + margin
    y = half_width + margin
    stop = [(xf, y), (xf, -y), (-rear - margin, -y), (-rear - margin, y)]
    xs = xf + slow_extra
    slow = [(xs, y + 0.1), (xs, -y - 0.1), (-rear - margin, -y - 0.1), (-rear - margin, y + 0.1)]
    return {"stop": stop, "slow": slow, "s_stop": s}


class Polygon:
    def __init__(self, name, points, action, min_points=1, slowdown_ratio=0.5, linear_limit=0.3, angular_limit=0.5,
                 time_before_collision=2.0, simulation_time_step=0.1):
        self.name, self.points, self.action, self.min_points = name, points, action, min_points
        self.slowdown_ratio, self.linear_limit, self.angular_limit = slowdown_ratio, linear_limit, angular_limit
        self.time_before_collision, self.simulation_time_step = time_before_collision, simulation_time_step

    def count(self, pts):
        return sum(1 for p in pts if point_in_polygon(p, self.points))


def _transform(poly, dx, dy, dyaw):
    c, s = math.cos(dyaw), math.sin(dyaw)
    return [(dx + c * x - s * y, dy + s * x + c * y) for x, y in poly]


def collision_time(footprint, cmd, pts, horizon, step, min_points=1):
    """Thời gian tới va chạm khi giữ nguyên cmd=(vx,vy,wz); None nếu không va chạm trong `horizon`."""
    vx, vy, wz = cmd
    t = 0.0
    x = y = th = 0.0
    while t <= horizon + 1e-9:
        poly = _transform(footprint, x, y, th)
        if sum(1 for p in pts if point_in_polygon(p, poly)) >= min_points:
            return t
        x += (vx * math.cos(th) - vy * math.sin(th)) * step
        y += (vx * math.sin(th) + vy * math.cos(th)) * step
        th += wz * step
        t += step
    return None


class CollisionMonitor:
    def __init__(self, polygons, source_timeout=1.0):
        self.polygons, self.source_timeout = polygons, source_timeout

    def process(self, cmd, sources, now):
        """cmd=(vx,vy,wz). sources: {tên: (stamp, [(x,y)...])} trong khung base_link.
        Trả (cmd_out, info) với info={'active': [tên vùng], 'stale': [tên nguồn]}.
        Nguồn quá hạn (now - stamp > source_timeout) → dừng."""
        info = {"active": [], "stale": []}
        pts = []
        for name, (stamp, p) in sources.items():
            if now - stamp > self.source_timeout:
                info["stale"].append(name)
            pts.extend(p)
        if info["stale"]:
            return (0.0, 0.0, 0.0), info
        scale = 1.0
        lin_lim, ang_lim = None, None
        for poly in self.polygons:
            if poly.action == "approach":
                tc = collision_time(poly.points, cmd, pts, poly.time_before_collision, poly.simulation_time_step,
                                    poly.min_points)
                if tc is not None:
                    info["active"].append(poly.name)
                    scale = min(scale, tc / poly.time_before_collision)
                continue
            if poly.count(pts) < poly.min_points:
                continue
            info["active"].append(poly.name)
            if poly.action == "stop":
                return (0.0, 0.0, 0.0), info
            if poly.action == "slowdown":
                scale = min(scale, poly.slowdown_ratio)
            elif poly.action == "limit":
                lin_lim = poly.linear_limit if lin_lim is None else min(lin_lim, poly.linear_limit)
                ang_lim = poly.angular_limit if ang_lim is None else min(ang_lim, poly.angular_limit)
        vx, vy, wz = (c * scale for c in cmd)
        if lin_lim is not None:
            sp = math.hypot(vx, vy)
            if sp > lin_lim:
                vx, vy = vx * lin_lim / sp, vy * lin_lim / sp
            wz = max(-ang_lim, min(ang_lim, wz))
        return (vx, vy, wz), info

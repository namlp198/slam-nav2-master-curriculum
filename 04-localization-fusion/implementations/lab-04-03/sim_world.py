"""Thế giới 2D cho LAB-04-03 (cho sẵn): bản đồ là các đoạn tường, LiDAR giả lập, quỹ đạo robot."""
import math
import random

# phòng 12×8 m với một cột và một vách lệch → không đối xứng
WALLS = [((0, 0), (12, 0)), ((12, 0), (12, 8)), ((12, 8), (0, 8)), ((0, 8), (0, 0)),
         ((4, 0), (4, 3)), ((8, 8), (8, 5)), ((6, 3.5), (7, 3.5)), ((7, 3.5), (7, 4.5)), ((7, 4.5), (6, 4.5)), ((6, 4.5), (6, 3.5))]
BEAMS = [i * 2 * math.pi / 16 for i in range(16)]


def ray_segment(ox, oy, dx, dy, a, b):
    """Khoảng cách dọc tia (ox,oy)+t·(dx,dy), t ≥ 0, tới đoạn ab; None nếu không cắt."""
    ex, ey = b[0] - a[0], b[1] - a[1]
    den = dx * ey - dy * ex
    if abs(den) < 1e-12:
        return None
    t = ((a[0] - ox) * ey - (a[1] - oy) * ex) / den
    u = ((a[0] - ox) * dy - (a[1] - oy) * dx) / den
    return t if t >= 0 and 0 <= u <= 1 else None


def scan_at(pose, walls=WALLS, max_range=15.0, sigma=0.0, rng=None):
    out = []
    for a in BEAMS:
        th = pose[2] + a
        best = max_range
        for s in walls:
            t = ray_segment(pose[0], pose[1], math.cos(th), math.sin(th), s[0], s[1])
            if t is not None and t < best:
                best = t
        out.append(best + (rng.gauss(0, sigma) if sigma and rng else 0.0))
    return out


def trajectory(n=40):
    """Đi một vòng quanh phòng: trả danh sách (x, y, yaw) thật và chuyển động (dist, dyaw) giữa các bước."""
    pts = []
    for k in range(n):
        s = 2 * math.pi * k / n
        pts.append((6 + 3.0 * math.cos(s) - 0.8, 4 + 2.0 * math.sin(s) + 0.2 * math.sin(3 * s), s + math.pi / 2))
    moves = []
    for a, b in zip(pts, pts[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        heading = math.atan2(b[1] - a[1], b[0] - a[0])
        moves.append((heading - a[2], d, b[2] - heading))      # xoay-tịnh tiến-xoay (mô hình odometry của AMCL)
    return pts, moves

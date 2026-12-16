"""Mô phỏng quét mặt phẳng đứng cho chướng ngại âm (CHO SẴN, không sửa).
Cảm biến ở độ cao h, các tia chúc xuống `depressions_deg` so với phương ngang. Mặt đất z=0;
hố/mép rơi từ x=edge_x rộng `width`, sâu `depth`."""
import math
import random


def scan(sensor_x, h, depressions_deg, edge_x, width, depth, max_range=20.0, noise=0.0, rng=None):
    far = edge_x + width
    out = []
    for dep in depressions_deg:
        t = math.tan(math.radians(dep))
        xg = sensor_x + h / t
        if not (edge_x <= xg < far):
            r = math.hypot(xg - sensor_x, h)
        else:
            z_far = h - (far - sensor_x) * t
            xb = sensor_x + (h + depth) / t
            if xb < far:
                r = math.hypot(xb - sensor_x, h + depth)
            else:
                r = math.hypot(far - sensor_x, h - z_far)
        if r > max_range:
            out.append(None)
        else:
            if noise and rng is not None:
                r += rng.gauss(0, noise)
            out.append(r)
    return out


def make_depressions(lo=2.0, hi=40.0, step=0.25):
    n = int(round((hi - lo) / step)) + 1
    return [lo + k * step for k in range(n)]

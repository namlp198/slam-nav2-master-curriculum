"""Cảnh 3D cho LAB-02-08 (hạ tầng cho sẵn): lấy mẫu điểm trên các mặt phẳng, trả (điểm, pháp tuyến) trong khung cảm biến.

Cảnh:
  'corridor'      hành lang dài 30 m: sàn, trần, hai tường bên (cảm biến ở giữa, cách sàn 1.5 m)
  'open_field'    chỉ có mặt sàn rộng (đồng trống)
  'room'          phòng kín 10 × 6 × 3 m (6 mặt)
  'corridor_pillar' như 'corridor' nhưng có một cột nhỏ ở phía trước (ít điểm) – suy biến một phần
Điểm chỉ lấy trong tầm ≤ RANGE của cảm biến. Pháp tuyến chính xác (có thể thêm nhiễu hướng).
"""
import math
import random

RANGE = 15.0


def _planes(name):
    """Mỗi mặt: (gốc, e1, e2, n, độ dài1, độ dài2, ...) trong khung thế giới; cảm biến ở gốc thế giới."""
    if name in ('corridor', 'corridor_pillar'):
        L = 30.0
        pl = [((-L / 2, -1.5, -1.5), (1, 0, 0), (0, 1, 0), (0, 0, 1), L, 3.0),           # sàn
              ((-L / 2, -1.5, 1.5), (1, 0, 0), (0, 1, 0), (0, 0, -1), L, 3.0),          # trần
              ((-L / 2, -1.5, -1.5), (1, 0, 0), (0, 0, 1), (0, 1, 0), L, 3.0),           # tường y = −1.5
              ((-L / 2, 1.5, -1.5), (1, 0, 0), (0, 0, 1), (0, -1, 0), L, 3.0)]           # tường y = +1.5
        if name == 'corridor_pillar':
            # cột 0.4 × 0.4 cao 3 m ở x = 8, y = 0: hai mặt hướng về cảm biến (x) và hai mặt bên (y)
            pl.append(((8.0, -0.2, -1.5), (0, 1, 0), (0, 0, 1), (-1, 0, 0), 0.4, 3.0))
            pl.append(((8.0, -0.2, -1.5), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.4, 3.0))
            pl.append(((8.0, 0.2, -1.5), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.4, 3.0))
        return pl
    if name == 'open_field':
        return [((-RANGE, -RANGE, -1.0), (1, 0, 0), (0, 1, 0), (0, 0, 1), 2 * RANGE, 2 * RANGE)]
    if name == 'room':
        return [((-5, -3, -1.5), (1, 0, 0), (0, 1, 0), (0, 0, 1), 10.0, 6.0),
                ((-5, -3, 1.5), (1, 0, 0), (0, 1, 0), (0, 0, -1), 10.0, 6.0),
                ((-5, -3, -1.5), (1, 0, 0), (0, 0, 1), (0, 1, 0), 10.0, 3.0),
                ((-5, 3, -1.5), (1, 0, 0), (0, 0, 1), (0, -1, 0), 10.0, 3.0),
                ((-5, -3, -1.5), (0, 1, 0), (0, 0, 1), (1, 0, 0), 6.0, 3.0),
                ((5, -3, -1.5), (0, 1, 0), (0, 0, 1), (-1, 0, 0), 6.0, 3.0)]
    raise ValueError(name)


def sample_scene(name, n_per_plane=200, seed=0, normal_noise=0.0):
    rng = random.Random(seed)
    pts, nrm = [], []
    for (o, e1, e2, n, l1, l2) in _planes(name):
        cnt = 0
        tries = 0
        while cnt < n_per_plane and tries < 100 * n_per_plane:
            tries += 1
            a, b = rng.uniform(0, l1), rng.uniform(0, l2)
            p = tuple(o[k] + a * e1[k] + b * e2[k] for k in range(3))
            if math.sqrt(sum(x * x for x in p)) > RANGE:
                continue
            pts.append(p)
            nn = list(n)
            if normal_noise:
                nn = [x + rng.gauss(0, normal_noise) for x in nn]
                s = math.sqrt(sum(x * x for x in nn))
                nn = [x / s for x in nn]
            nrm.append(tuple(nn))
            cnt += 1
    return pts, nrm

"""Cảnh địa hình tổng hợp + đám mây điểm kiểu LiDAR (CHO SẴN, không sửa).
Vùng x∈[0,16], y∈[-4,4]: nền phẳng; dốc 10° ở x∈[4,8] rồi cao nguyên 0.705 m;
vỉa cao 0.12 m ở y≥3; hố (không có điểm) ở x∈[12,13], y∈[-1,1]; hộp cao 0.5 m trên mặt đất tại (10,-2) kích thước 0.4×0.4."""
import math
import random

RAMP_DEG = 10.0
CURB = 0.12
BOX = (9.8, 10.2, -2.2, -1.8, 0.5)   # x0,x1,y0,y1,cao
HOLE = (12.0, 13.0, -1.0, 1.0)
EXTENT = (0.0, 16.0, -4.0, 4.0)


def terrain(x, y):
    """Độ cao mặt đất thật (không kể hộp)."""
    t = math.tan(math.radians(RAMP_DEG))
    if x < 4:
        z = 0.0
    elif x < 8:
        z = (x - 4) * t
    else:
        z = 4 * t
    if y >= 3.0:
        z += CURB
    return z


def in_hole(x, y):
    return HOLE[0] <= x <= HOLE[1] and HOLE[2] <= y <= HOLE[3]


def in_box(x, y):
    return BOX[0] <= x <= BOX[1] and BOX[2] <= y <= BOX[3]


def sample_cloud(seed=0, spacing=0.08, noise=0.01):
    """Trả (points, labels): points=[(x,y,z)], labels='ground'|'box'. Hố không có điểm."""
    rng = random.Random(seed)
    x0, x1, y0, y1 = EXTENT
    pts, lab = [], []
    nx, ny = int((x1 - x0) / spacing), int((y1 - y0) / spacing)
    for i in range(nx):
        for j in range(ny):
            x = x0 + (i + rng.random()) * spacing
            y = y0 + (j + rng.random()) * spacing
            if in_hole(x, y):
                continue
            if in_box(x, y):
                pts.append((x, y, terrain(x, y) + BOX[4] + rng.gauss(0, noise)))
                lab.append("box")
            else:
                pts.append((x, y, terrain(x, y) + rng.gauss(0, noise)))
                lab.append("ground")
    return pts, lab

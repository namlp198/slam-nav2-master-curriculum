"""LAB-01-01 — lời giải tham khảo: occupancy grid 2D bằng log-odds. Chỉ xem sau khi tự làm."""
import math


def logodds(p):
    return math.log(p / (1.0 - p))


def prob(l):
    return 1.0 / (1.0 + math.exp(-l))


def bresenham(c0, r0, c1, r1):
    """Các ô (cột, hàng) trên đoạn thẳng từ (c0, r0) đến (c1, r1), gồm cả hai đầu, theo thứ tự từ đầu đến cuối."""
    dc, dr = abs(c1 - c0), abs(r1 - r0)
    sc = 1 if c1 >= c0 else -1
    sr = 1 if r1 >= r0 else -1
    out = []
    c, r = c0, r0
    if dc >= dr:
        err = dc / 2.0
        for _ in range(dc + 1):
            out.append((c, r))
            err -= dr
            if err < 0:
                r += sr
                err += dc
            c += sc
    else:
        err = dr / 2.0
        for _ in range(dr + 1):
            out.append((c, r))
            err -= dc
            if err < 0:
                c += sc
                err += dr
            r += sr
    return out


class Grid:
    def __init__(self, width, height, res, origin=(0.0, 0.0), p_hit=0.7, p_miss=0.4, l_min=-2.0, l_max=3.5):
        self.width, self.height, self.res, self.origin = width, height, res, origin
        self.l_occ, self.l_free = logodds(p_hit), logodds(p_miss)
        self.l_min, self.l_max = l_min, l_max
        self.l = [[0.0] * width for _ in range(height)]    # l[hàng][cột]; 0 ⇔ p = 0.5 (chưa biết)

    def in_bounds(self, c, r):
        return 0 <= c < self.width and 0 <= r < self.height

    def world_to_cell(self, x, y):
        c = int(math.floor((x - self.origin[0]) / self.res))
        r = int(math.floor((y - self.origin[1]) / self.res))
        return (c, r) if self.in_bounds(c, r) else None

    def update_cell(self, c, r, inc):
        if self.in_bounds(c, r):
            self.l[r][c] = min(self.l_max, max(self.l_min, self.l[r][c] + inc))

    def prob_at(self, c, r):
        return prob(self.l[r][c])

    def integrate_ray(self, x0, y0, x1, y1, hit=True):
        a = self.world_to_cell(x0, y0)
        b = self.world_to_cell(x1, y1)
        if a is None:
            return
        if b is None:   # điểm cuối ngoài lưới: cắt đoạn tại biên bằng cách rút ngắn dần
            for k in range(99, 0, -1):
                b = self.world_to_cell(x0 + (x1 - x0) * k / 100.0, y0 + (y1 - y0) * k / 100.0)
                if b is not None:
                    break
            hit = False
            if b is None:
                return
        cells = bresenham(a[0], a[1], b[0], b[1])
        for c, r in cells[:-1]:
            self.update_cell(c, r, self.l_free)
        c, r = cells[-1]
        self.update_cell(c, r, self.l_occ if hit else self.l_free)

    def integrate_scan(self, pose, angles, ranges, max_range):
        x, y, th = pose
        for a, rg in zip(angles, ranges):
            hit = math.isfinite(rg) and rg < max_range
            d = rg if hit else max_range
            ang = th + a
            self.integrate_ray(x, y, x + d * math.cos(ang), y + d * math.sin(ang), hit=hit)

    def to_msg_data(self, occ_thresh=0.65, free_thresh=0.25):
        """Dữ liệu phẳng kiểu nav_msgs/OccupancyGrid: -1 chưa biết, 0 trống, 100 chiếm (chỉ số = hàng*rộng + cột)."""
        out = []
        for r in range(self.height):
            for c in range(self.width):
                p = self.prob_at(c, r)
                if self.l[r][c] == 0.0:
                    out.append(-1)
                elif p >= occ_thresh:
                    out.append(100)
                elif p <= free_thresh:
                    out.append(0)
                else:
                    out.append(-1)
        return out

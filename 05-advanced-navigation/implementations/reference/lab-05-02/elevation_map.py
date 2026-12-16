"""LAB-05-02 — bản đồ độ cao 2.5D và phân đoạn mặt đất (lời giải tham khảo)."""
import math


class ElevationMap:
    def __init__(self, res, x0, y0, nx, ny, min_count=1, conf_k=3.0):
        self.res, self.x0, self.y0, self.nx, self.ny = res, x0, y0, nx, ny
        self.min_count, self.conf_k = min_count, conf_k
        n = nx * ny
        self._n = [0] * n
        self._mean = [0.0] * n
        self._m2 = [0.0] * n
        self._min = [math.inf] * n
        self._max = [-math.inf] * n

    def index(self, x, y):
        i = math.floor((x - self.x0) / self.res)
        j = math.floor((y - self.y0) / self.res)
        if 0 <= i < self.nx and 0 <= j < self.ny:
            return i, j
        return None

    def _k(self, i, j):
        return j * self.nx + i

    def insert(self, points):
        for x, y, z in points:
            ij = self.index(x, y)
            if ij is None:
                continue
            k = self._k(*ij)
            self._n[k] += 1
            d = z - self._mean[k]
            self._mean[k] += d / self._n[k]
            self._m2[k] += d * (z - self._mean[k])     # Welford
            self._min[k] = min(self._min[k], z)
            self._max[k] = max(self._max[k], z)

    def count(self, i, j):
        return self._n[self._k(i, j)]

    def _known(self, i, j):
        return self._n[self._k(i, j)] >= self.min_count

    def height(self, i, j):
        return self._mean[self._k(i, j)] if self._known(i, j) else None

    def height_max(self, i, j):
        return self._max[self._k(i, j)] if self._known(i, j) else None

    def height_min(self, i, j):
        return self._min[self._k(i, j)] if self._known(i, j) else None

    def variance(self, i, j):
        k = self._k(i, j)
        return self._m2[k] / (self._n[k] - 1) if self._n[k] > 1 else None

    def confidence(self, i, j):
        return 1.0 - math.exp(-self._n[self._k(i, j)] / self.conf_k)

    def to_array(self):
        return [[self.height(i, j) for i in range(self.nx)] for j in range(self.ny)]


def segment_ground(points, res, thresh=0.2, radius=1):
    """Mặt đất = điểm có z − (min z trong lân cận (2r+1)² ô) ≤ thresh. Trả (ground, nonground)."""
    cell_min = {}
    for x, y, z in points:
        c = (math.floor(x / res), math.floor(y / res))
        if z < cell_min.get(c, math.inf):
            cell_min[c] = z
    local = {}
    for (i, j) in cell_min:
        m = math.inf
        for di in range(-radius, radius + 1):
            for dj in range(-radius, radius + 1):
                v = cell_min.get((i + di, j + dj))
                if v is not None and v < m:
                    m = v
        local[(i, j)] = m
    ground, non = [], []
    for p in points:
        c = (math.floor(p[0] / res), math.floor(p[1] / res))
        (ground if p[2] - local[c] <= thresh else non).append(p)
    return ground, non

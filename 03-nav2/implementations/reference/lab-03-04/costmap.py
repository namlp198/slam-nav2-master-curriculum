"""LAB-03-04 — tham khảo: costmap, inflation, footprint, raytracing (chỉ thư viện chuẩn)."""
import math

FREE, INSCRIBED, LETHAL, UNKNOWN = 0, 253, 254, 255
MAX_NON_OBSTACLE = 252


def inflation_cost(d, r_ins, r_infl, k):
    """Chi phí theo khoảng cách d (m) tới vật cản gần nhất."""
    if d <= 0.0:
        return LETHAL
    if d <= r_ins:
        return INSCRIBED
    if d <= r_infl:
        return int(MAX_NON_OBSTACLE * math.exp(-k * (d - r_ins)))
    return FREE


def min_inflation_radius(r_ins, k, floor_cost=1):
    """r_infl nhỏ nhất để chi phí tại biên không lớn hơn floor_cost (tránh vách chi phí)."""
    return r_ins + math.log(MAX_NON_OBSTACLE / floor_cost) / k


def gap_center_cost(width, r_ins, r_infl, k):
    """Chi phí tại tâm khe rộng `width` giữa hai tường song song (cách mỗi tường width/2)."""
    return inflation_cost(width / 2.0, r_ins, r_infl, k)


def inflate(w, h, res, obstacles, r_ins, r_infl, k):
    """Lưới h×w (hàng = y) chi phí; `obstacles` là tập (cx, cy). Khoảng cách Euclid giữa tâm ô."""
    reach = int(math.ceil(r_infl / res))
    grid = [[FREE] * w for _ in range(h)]
    for (ox, oy) in obstacles:
        for dy in range(-reach, reach + 1):
            for dx in range(-reach, reach + 1):
                x, y = ox + dx, oy + dy
                if 0 <= x < w and 0 <= y < h:
                    c = inflation_cost(math.hypot(dx, dy) * res, r_ins, r_infl, k)
                    if c > grid[y][x]:
                        grid[y][x] = c
    return grid


def footprint_radii(poly):
    """(r_ins, r_circ) của đa giác footprint trong khung base_link (gốc nằm trong đa giác)."""
    n = len(poly)
    r_circ = max(math.hypot(x, y) for x, y in poly)
    r_ins = float("inf")
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        ex, ey = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, -(x1 * ex + y1 * ey) / (ex * ex + ey * ey)))
        r_ins = min(r_ins, math.hypot(x1 + t * ex, y1 + t * ey))
    return r_ins, r_circ


def point_in_polygon(p, poly):
    x, y = p
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            if x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
    return inside


def footprint_collides(poly, pose, occupied_points):
    """pose=(x,y,yaw) trong khung thế giới; occupied_points: danh sách (x,y) thế giới."""
    x0, y0, yaw = pose
    c, s = math.cos(yaw), math.sin(yaw)
    world = [(x0 + c * px - s * py, y0 + s * px + c * py) for px, py in poly]
    return any(point_in_polygon(p, world) for p in occupied_points)


def bresenham(x0, y0, x1, y1):
    """Các ô trên đoạn (x0,y0)→(x1,y1), gồm cả hai đầu."""
    cells = []
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        cells.append((x0, y0))
        if (x0, y0) == (x1, y1):
            return cells
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def apply_observation(occ, sensor, hits, res, obstacle_max_range, raytrace_max_range, clearing=True, marking=True):
    """Cập nhật tập ô bị chiếm `occ` (set các (cx,cy)) từ một lần quét.
    sensor, hits: tọa độ ô. Điểm trong obstacle_max_range → mark; ô trên tia (tới raytrace_max_range) → clear."""
    sx, sy = sensor
    for (hx, hy) in hits:
        rng = math.hypot(hx - sx, hy - sy) * res
        ray = bresenham(sx, sy, hx, hy)
        if clearing:
            for (cx, cy) in ray[:-1]:
                if math.hypot(cx - sx, cy - sy) * res <= raytrace_max_range:
                    occ.discard((cx, cy))
        if marking and rng <= obstacle_max_range:
            occ.add((hx, hy))
    return occ


def window_cells(width_m, height_m, res):
    return int(round(width_m / res)) * int(round(height_m / res))

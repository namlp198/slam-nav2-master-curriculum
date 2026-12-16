"""LAB-05-03 — chi phí vượt địa hình từ độ dốc, độ gồ ghề, độ cao bậc (lời giải tham khảo)."""
import math

LETHAL = 1.0
UNKNOWN_SPEED = 0.3

# Giá trị khởi điểm minh họa; PHẢI hiệu chỉnh theo robot thật (xem bài 5.5).
PROFILES = {
    "P-DD": dict(max_slope=10.0, max_step=0.03, max_rough=0.04),
    "P-SS": dict(max_slope=25.0, max_step=0.12, max_rough=0.10),
    "P-AK": dict(max_slope=12.0, max_step=0.05, max_rough=0.06),
    "P-OM": dict(max_slope=8.0, max_step=0.02, max_rough=0.03),
    "P-LG": dict(max_slope=30.0, max_step=0.20, max_rough=0.12),
}


def _at(h, i, j):
    if 0 <= j < len(h) and 0 <= i < len(h[0]):
        return h[j][i]
    return None


def _grad(h, i, j, di, dj, res):
    c = h[j][i]
    a, b = _at(h, i - di, j - dj), _at(h, i + di, j + dj)
    if a is not None and b is not None:
        return (b - a) / (2 * res)
    if b is not None:
        return (b - c) / res
    if a is not None:
        return (c - a) / res
    return None


def slope_map(h, res):
    out = []
    for j in range(len(h)):
        row = []
        for i in range(len(h[0])):
            if h[j][i] is None:
                row.append(None)
                continue
            gx, gy = _grad(h, i, j, 1, 0, res), _grad(h, i, j, 0, 1, res)
            if gx is None and gy is None:
                row.append(None)
            else:
                row.append(math.degrees(math.atan(math.hypot(gx or 0.0, gy or 0.0))))
        out.append(row)
    return out


def step_map(h):
    out = []
    for j in range(len(h)):
        row = []
        for i in range(len(h[0])):
            c = h[j][i]
            if c is None:
                row.append(None)
                continue
            d = [abs(c - n) for n in (_at(h, i - 1, j), _at(h, i + 1, j), _at(h, i, j - 1), _at(h, i, j + 1)) if n is not None]
            row.append(max(d) if d else None)
        out.append(row)
    return out


def roughness_map(h):
    """|z − trung bình 8 lân cận đã biết| (0 trên mặt phẳng/dốc đều)."""
    out = []
    for j in range(len(h)):
        row = []
        for i in range(len(h[0])):
            c = h[j][i]
            if c is None:
                row.append(None)
                continue
            nb = [_at(h, i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]
            nb = [v for v in nb if v is not None]
            if len(nb) < 3:
                row.append(None)
            else:
                row.append(abs(c - sum(nb) / len(nb)))
        out.append(row)
    return out


def cost_cell(slope, step, rough, prof):
    if slope is None or step is None or rough is None:
        return None
    worst = max(slope / prof["max_slope"], step / prof["max_step"], rough / prof["max_rough"])
    if worst >= 1.0:
        return LETHAL
    return worst * worst


def cost_grid(h, res, prof):
    s, st, r = slope_map(h, res), step_map(h), roughness_map(h)
    out = []
    for j in range(len(h)):
        row = []
        for i in range(len(h[0])):
            if h[j][i] is None:
                row.append(None)
                continue
            # biên có ít lân cận: roughness None → bỏ qua thành phần đó (không loại ô)
            rr = r[j][i] if r[j][i] is not None else 0.0
            row.append(cost_cell(s[j][i], st[j][i], rr, prof))
        out.append(row)
    return out


def to_costmap_byte(c):
    if c is None:
        return 255
    if c >= LETHAL:
        return 254
    return min(252, int(c * 252))


def blend_confidence(c, conf, unknown_cost=0.5):
    """Độ tin cậy thấp kéo chi phí về `unknown_cost`; lethal giữ nguyên."""
    if c >= LETHAL:
        return LETHAL
    return max(c, (1.0 - conf) * unknown_cost)


def speed_factor(c, v_min_factor=0.2):
    """Hệ số giảm tốc từ chi phí: 1 ở c=0, v_min_factor ở sát lethal, 0 ở lethal; ô chưa biết đi chậm."""
    if c is None:
        return UNKNOWN_SPEED
    if c >= LETHAL:
        return 0.0
    return 1.0 - (1.0 - v_min_factor) * c

"""Mô phỏng nhiễu loạn nền tảng cho LAB-02-07 (hạ tầng cho sẵn).

scan2d_pitched: LiDAR 2D cao h trên sàn phẳng z = −h (gốc ở cảm biến, z hướng lên), mặt phẳng quét chúc xuống `pitch` (rad)
quanh trục y: tia theo góc φ có hướng d = (cosφ·cosθ, sinφ, −cosφ·sinθ) trong khung trọng lực.
Hành lang: tường bên y = ±S, tường trước x = W_FRONT (xa), tường sau x = −W_BACK. Trả [(φ, r, cờ_sàn)].
"""
import math

W_FRONT, W_BACK, S = 20.0, 6.0, 3.0
R_MAX = 30.0


def scan2d_pitched(h, pitch, step_deg=1.0):
    out = []
    n = int(round(360.0 / step_deg))
    for k in range(n):
        phi = math.radians(-180.0 + k * step_deg)
        d = (math.cos(phi) * math.cos(pitch), math.sin(phi), -math.cos(phi) * math.sin(pitch))
        cands = []
        if d[2] < -1e-12:
            cands.append((-h / d[2], True))                       # sàn: z = −h
        if d[0] > 1e-12:
            cands.append((W_FRONT / d[0], False))
        if d[0] < -1e-12:
            cands.append((-W_BACK / d[0], False))
        if d[1] > 1e-12:
            cands.append((S / d[1], False))
        if d[1] < -1e-12:
            cands.append((-S / d[1], False))
        r, is_floor = min(cands)
        out.append((phi, r if r <= R_MAX else float('inf'), is_floor))
    return out


def make_edge_scan():
    """Mép vật: φ < 0 thấy mặt phẳng x = 2 m, φ ≥ 1° thấy mặt phẳng x = 5 m; hai tia φ = 0, 0.5° chạm mép
    (pixel hỗn hợp) nên có tầm trung gian 3 m và 4 m. Trả (angles, ranges, chỉ số điểm hỗn hợp)."""
    angles, ranges, mixed = [], [], []
    for k in range(121):
        deg = -30.0 + 0.5 * k
        phi = math.radians(deg)
        if deg < 0:
            r = 2.0 / math.cos(phi)
        elif deg == 0.0:
            r = 3.0
            mixed.append(k)
        elif deg == 0.5:
            r = 4.0
            mixed.append(k)
        else:
            r = 5.0 / math.cos(phi)
        angles.append(phi)
        ranges.append(r)
    return angles, ranges, mixed

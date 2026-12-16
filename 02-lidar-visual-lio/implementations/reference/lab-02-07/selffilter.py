"""LAB-02-07: lời giải tham khảo (chỉ xem sau khi bạn đã tự làm)."""
import math

import mini_linalg as ml


def ground_hit_range(h, pitch):
    """Tia ngang chúc xuống `pitch` chạm sàn ở h / sin(pitch) (bài 2.2 mục 4.1)."""
    return h / math.sin(pitch)


def scan_to_gravity_frame(angles, ranges, roll, pitch):
    """Điểm 3D trong khung trọng lực (z lên, gốc ở cảm biến). R = Ry(pitch)·Rx(roll); bỏ tia vô hạn/NaN."""
    Rx = ml.so3_exp([roll, 0.0, 0.0])
    Ry = ml.so3_exp([0.0, pitch, 0.0])
    R = ml.matmul(Ry, Rx)
    out = []
    for a, r in zip(angles, ranges):
        if not math.isfinite(r):
            continue
        out.append(tuple(ml.matvec(R, [r * math.cos(a), r * math.sin(a), 0.0])))
    return out


def remove_ground(points_g, h, tol):
    """Bỏ điểm chạm sàn (z ≈ −h): giữ điểm có z > −h + tol."""
    return [p for p in points_g if p[2] > -h + tol]


def box_self_filter(points_b, box, margin):
    """box = (xmin, xmax, ymin, ymax, zmin, zmax) trong khung base. margin: số hoặc (trước, sau, trái, phải)."""
    if isinstance(margin, (int, float)):
        margin = (margin,) * 4
    mf, mr, ml_, mrt = margin
    xmin, xmax, ymin, ymax, zmin, zmax = box
    out = []
    for p in points_b:
        inside = (xmin - mr <= p[0] <= xmax + mf and ymin - mrt <= p[1] <= ymax + ml_
                  and zmin - min(margin) <= p[2] <= zmax + min(margin))
        if not inside:
            out.append(p)
    return out


def margin_budget(sigma_ext, v_max, latency, tolerance):
    """δ ≥ σ_extrinsic + v·t_trễ + dung sai cơ khí (bài 2.2 mục 4.6)."""
    return sigma_ext + v_max * latency + tolerance


def shadow_filter(angles, ranges, min_incidence_deg):
    """Giữ chỉ số tia mà đoạn nối với hai láng giềng không gần song song với tia (pixel hỗn hợp có góc nhỏ)."""
    n = len(ranges)
    pts = [(r * math.cos(a), r * math.sin(a)) for a, r in zip(angles, ranges)]
    bad = set()
    for i in range(n - 1):
        j = i + 1
        for k in (i, j):
            ray = (math.cos(angles[k]), math.sin(angles[k]))
            vx, vy = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
            nv = math.hypot(vx, vy)
            if nv < 1e-12:
                continue
            c = abs(ray[0] * vx + ray[1] * vy) / nv
            alpha = math.degrees(math.acos(min(1.0, c)))           # góc giữa tia và đoạn nối, trong [0°, 90°]
            if alpha < min_incidence_deg:
                bad.add(k)
    return [i for i in range(n) if i not in bad]


def transmissibility(f_d, f_n):
    r = f_d / f_n
    return 1.0 / abs(r * r - 1.0)


def choose_natural_freq(f_d, t_max):
    """f_n lớn nhất sao cho T ≤ t_max (r > 1): r = sqrt(1 + 1/T)."""
    return f_d / math.sqrt(1.0 + 1.0 / t_max)

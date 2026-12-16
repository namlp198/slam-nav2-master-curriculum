"""LAB-02-04: lời giải tham khảo (chỉ xem sau khi bạn đã tự làm). Đánh giá quỹ đạo kiểu TUM: ATE, RPE, căn chỉnh."""
import math
import statistics

import geo3d as g3
import mini_linalg as ml


def parse_tum(text):
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        v = [float(x) for x in line.split()]
        if len(v) != 8:
            raise ValueError('dòng TUM cần 8 số: ' + line)
        out.append((v[0], (v[1], v[2], v[3]), (v[4], v[5], v[6], v[7])))
    return out


def associate(est, gt, max_diff, t_offset=0.0):
    """Với mỗi mẫu ước lượng (thời gian + t_offset) lấy mẫu GT gần nhất trong max_diff; mỗi GT dùng tối đa một lần
    (giữ cặp gần nhất). Trả danh sách (i, j) theo i tăng dần."""
    best = {}
    for i, (t, _, _) in enumerate(est):
        te = t + t_offset
        j = min(range(len(gt)), key=lambda k: abs(gt[k][0] - te))
        d = abs(gt[j][0] - te)
        if d <= max_diff and (j not in best or d < best[j][0]):
            best[j] = (d, i)
    return sorted((i, j) for j, (d, i) in best.items())


def umeyama(P, Q, with_scale=False):
    """(c, R, t) cực tiểu Σ‖q − (c R p + t)‖²."""
    n = len(P)
    mp = [sum(p[k] for p in P) / n for k in range(3)]
    mq = [sum(q[k] for q in Q) / n for k in range(3)]
    Pc = [g3.vsub(list(p), mp) for p in P]
    Qc = [g3.vsub(list(q), mq) for q in Q]
    R = g3.horn_rotation(Pc, Qc)
    c = 1.0
    if with_scale:
        num = sum(sum(a * b for a, b in zip(ml.matvec(R, pc), qc)) for pc, qc in zip(Pc, Qc))
        den = sum(sum(a * a for a in pc) for pc in Pc)
        c = num / den
    t = g3.vsub(mq, [c * x for x in ml.matvec(R, mp)])
    return c, R, t


def _yaw_align(P, Q):
    n = len(P)
    mp = [sum(p[k] for p in P) / n for k in range(3)]
    mq = [sum(q[k] for q in Q) / n for k in range(3)]
    h11 = h12 = h21 = h22 = 0.0
    for p, q in zip(P, Q):
        a = (p[0] - mp[0], p[1] - mp[1])
        b = (q[0] - mq[0], q[1] - mq[1])
        h11 += a[0] * b[0]
        h12 += a[0] * b[1]
        h21 += a[1] * b[0]
        h22 += a[1] * b[1]
    th = math.atan2(h12 - h21, h11 + h22)
    R = ml.so3_exp([0.0, 0.0, th])
    t = g3.vsub(mq, ml.matvec(R, mp))
    return 1.0, R, t


def align_transform(P, Q, mode):
    if mode == 'none':
        return 1.0, ml.eye(3), [0.0, 0.0, 0.0]
    if mode == 'se3':
        return umeyama(P, Q, False)
    if mode == 'sim3':
        return umeyama(P, Q, True)
    if mode == 'yaw4':
        return _yaw_align(P, Q)
    raise ValueError(mode)


def _stats(errs):
    return {'rmse': math.sqrt(sum(e * e for e in errs) / len(errs)), 'mean': statistics.fmean(errs),
            'median': statistics.median(errs), 'max': max(errs), 'std': statistics.pstdev(errs), 'n': len(errs)}


def ate(est, gt, align='se3'):
    """est, gt: danh sách tư thế đã ghép cùng chỉ số. Trả thống kê sai số tịnh tiến và 'rot_rmse_deg'."""
    P = [p for (_, p, _) in est]
    Q = [p for (_, p, _) in gt]
    c, R, t = align_transform(P, Q, align)
    terr, rerr = [], []
    for (_, p, qe), (_, g, qg) in zip(est, gt):
        pa = g3.vadd([c * x for x in ml.matvec(R, list(p))], t)
        terr.append(math.sqrt(sum((a - b) ** 2 for a, b in zip(pa, g))))
        Ra = ml.matmul(R, g3.quat_to_R(qe))
        rerr.append(g3.rot_angle(ml.matmul(ml.transpose(g3.quat_to_R(qg)), Ra)))
    out = _stats(terr)
    out['rot_rmse_deg'] = math.degrees(math.sqrt(sum(e * e for e in rerr) / len(rerr)))
    return out


def _path_lengths(traj):
    s = [0.0]
    for a, b in zip(traj, traj[1:]):
        s.append(s[-1] + math.dist(a[1], b[1]))
    return s


def _rel(Ta, Tb):
    Ra, pa = g3.quat_to_R(Ta[2]), list(Ta[1])
    Rb, pb = g3.quat_to_R(Tb[2]), list(Tb[1])
    return ml.matmul(ml.transpose(Ra), Rb), ml.matvec(ml.transpose(Ra), g3.vsub(pb, pa))


def rpe(est, gt, delta, unit='m'):
    """unit='frames': j = i + delta. unit='m': j nhỏ nhất với độ dài đường đi GT s_j − s_i ≥ delta."""
    s = _path_lengths(gt)
    pairs = []
    if unit == 'frames':
        d = int(delta)
        pairs = [(i, i + d) for i in range(len(gt) - d)]
    else:
        j = 0
        for i in range(len(gt)):
            j = max(j, i + 1)
            while j < len(gt) and s[j] - s[i] < delta - 1e-9:
                j += 1
            if j >= len(gt):
                break
            pairs.append((i, j))
    terr, rerr = [], []
    for i, j in pairs:
        Rg, tg = _rel(gt[i], gt[j])
        Re, te = _rel(est[i], est[j])
        E_R = ml.matmul(ml.transpose(Rg), Re)
        E_t = ml.matvec(ml.transpose(Rg), g3.vsub(te, tg))
        terr.append(math.sqrt(sum(x * x for x in E_t)))
        rerr.append(g3.rot_angle(E_R))
    tr = math.sqrt(sum(e * e for e in terr) / len(terr))
    out = {'trans_rmse': tr, 'rot_rmse_deg': math.degrees(math.sqrt(sum(e * e for e in rerr) / len(rerr))), 'n': len(terr)}
    if unit == 'm':
        out['drift_pct'] = 100.0 * tr / delta
    return out

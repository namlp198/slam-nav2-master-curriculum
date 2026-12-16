"""LAB-04-06 — tham khảo: kiểm toán quyền sở hữu và tính liên tục của TF từ bản ghi (chỉ thư viện chuẩn).
Bản ghi: dict {t, parent, child, x, y, yaw, pub}."""
import math
from collections import defaultdict


def edges(records):
    return sorted({(r["parent"], r["child"]) for r in records})


def ownership(records):
    own = defaultdict(set)
    for r in records:
        own[(r["parent"], r["child"])].add(r["pub"])
    return dict(own)


def multi_publisher(records):
    """Các cạnh có > 1 nguồn phát (xung đột quyền sở hữu)."""
    return sorted(e for e, p in ownership(records).items() if len(p) > 1)


def multi_parent(records):
    """Các frame con có > 1 frame cha (TF phải là cây)."""
    par = defaultdict(set)
    for r in records:
        par[r["child"]].add(r["parent"])
    return sorted(c for c, p in par.items() if len(p) > 1)


def has_cycle(records):
    par = {}
    for r in records:
        par[r["child"]] = r["parent"]
    for start in par:
        seen, cur = set(), start
        while cur in par:
            if cur in seen:
                return True
            seen.add(cur)
            cur = par[cur]
    return False


def _series(records, edge):
    return sorted((r for r in records if (r["parent"], r["child"]) == edge), key=lambda r: r["t"])


def rate_hz(records, edge):
    s = _series(records, edge)
    if len(s) < 2:
        return 0.0
    return (len(s) - 1) / (s[-1]["t"] - s[0]["t"])


def jumps(records, edge, max_lin=0.2, max_ang=0.2):
    """Danh sách (t, dịch, góc) cho các bước liên tiếp vượt ngưỡng."""
    s = _series(records, edge)
    out = []
    for a, b in zip(s, s[1:]):
        d = math.hypot(b["x"] - a["x"], b["y"] - a["y"])
        w = abs((b["yaw"] - a["yaw"] + math.pi) % (2 * math.pi) - math.pi)
        if d > max_lin or w > max_ang:
            out.append((b["t"], d, w))
    return out


def stale_edges(records, now, timeout):
    last = {}
    for r in records:
        e = (r["parent"], r["child"])
        last[e] = max(last.get(e, -1e18), r["t"])
    return sorted(e for e, t in last.items() if now - t > timeout)


def audit(records, expected_owner, odom_edge=("odom", "base_link"), map_edge=("map", "odom"), now=None, timeout=1.0):
    """Báo cáo gộp. expected_owner: {cạnh: tên nguồn kỳ vọng}. Trả dict các mục lỗi."""
    own = ownership(records)
    wrong = sorted(e for e, p in own.items() if e in expected_owner and p != {expected_owner[e]})
    rep = {"multi_publisher": multi_publisher(records), "multi_parent": multi_parent(records), "cycle": has_cycle(records),
           "wrong_owner": wrong, "odom_jumps": jumps(records, odom_edge, 0.1, 0.1),
           "map_odom_jumps": jumps(records, map_edge, 0.5, 0.3)}
    if now is not None:
        rep["stale"] = stale_edges(records, now, timeout)
    return rep

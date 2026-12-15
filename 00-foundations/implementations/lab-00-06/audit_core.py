"""LAB-00-06: lõi phân tích thuần Python (không cần ROS) cho bộ kiểm tra cảm biến.

Mỗi mẫu là (t_recv, stamp, frame_id): thời điểm nhận (s), header.stamp (s), header.frame_id."""
import statistics

def compat(pub_reliability, sub_reliability, pub_durability="volatile", sub_durability="volatile"):
    """Quy tắc tương thích QoS của DDS: subscriber không được đòi mạnh hơn publisher. Trả (ok, lý do)."""
    r = {"best_effort": 0, "reliable": 1}; d = {"volatile": 0, "transient_local": 1}
    if r[sub_reliability] > r[pub_reliability]:
        return False, f"publisher {pub_reliability.upper()} nhưng subscriber đòi {sub_reliability.upper()}"
    if d[sub_durability] > d[pub_durability]:
        return False, f"publisher {pub_durability.upper()} nhưng subscriber đòi {sub_durability.upper()}"
    return True, "tương thích"

def analyze(samples, expected_hz, expected_frame, rate_tol=0.2, max_latency=0.1, jitter_frac=0.25):
    """Trả (findings, metrics). findings: danh sách (mức, mã, thông điệp), mức ∈ {FAIL, WARN}."""
    f, m = [], {}
    n = len(samples); m["n"] = n
    if n < 3:
        return [("FAIL", "NO_DATA", f"chỉ nhận {n} message: kiểm tra QoS/topic/nguồn")], m
    rt = [s[0] for s in samples]; st = [s[1] for s in samples]
    dts = [b - a for a, b in zip(rt, rt[1:])]
    hz = 1.0 / statistics.mean(dts); m["rate_hz"] = hz
    m["jitter_ms"] = statistics.pstdev(dts) * 1e3
    if abs(hz - expected_hz) > rate_tol * expected_hz:
        f.append(("FAIL", "RATE", f"tần số {hz:.2f} Hz, kỳ vọng {expected_hz:.2f} Hz ±{rate_tol*100:.0f}%"))
    if statistics.pstdev(dts) > jitter_frac / expected_hz:
        f.append(("WARN", "JITTER", f"jitter {m['jitter_ms']:.1f} ms lớn so với chu kỳ {1e3/expected_hz:.0f} ms"))
    lat = [a - b for a, b in zip(rt, st)]; m["latency_ms"] = statistics.mean(lat) * 1e3
    if any(s == 0 for s in st): f.append(("FAIL", "STAMP_ZERO", "header.stamp = 0 (driver không đóng dấu thời gian)"))
    else:
        if statistics.mean(lat) > max_latency: f.append(("FAIL", "STAMP_OLD", f"stamp trễ {m['latency_ms']:.0f} ms so với lúc nhận (lệch đồng hồ/use_sim_time?)"))
        if statistics.mean(lat) < -0.005: f.append(("FAIL", "STAMP_FUTURE", f"stamp ở TƯƠNG LAI {-m['latency_ms']:.0f} ms (tra TF sẽ extrapolation)"))
        if any(b <= a for a, b in zip(st, st[1:])): f.append(("FAIL", "STAMP_NONMONOTONIC", "stamp không tăng đơn điệu"))
        jumps = [b - a for a, b in zip(st, st[1:]) if b > a and (b - a) > 5.0 / expected_hz]
        if jumps: f.append(("WARN", "STAMP_JUMP", f"stamp nhảy {max(jumps):.2f} s (mất dữ liệu hoặc đồng hồ nhảy)"))
    frames = {s[2] for s in samples}
    if frames != {expected_frame}: f.append(("FAIL", "FRAME_ID", f"frame_id {sorted(frames)} khác kỳ vọng '{expected_frame}'"))
    return f, m

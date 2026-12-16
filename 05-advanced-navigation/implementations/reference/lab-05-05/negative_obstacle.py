"""LAB-05-05 — phát hiện chướng ngại âm (mép rơi) từ phép quét chúc xuống (lời giải tham khảo)."""
import math


def expected_range(h, dep_deg):
    """Tầm trả về kỳ vọng của tia chúc `dep_deg` trên mặt đất phẳng, cảm biến cao h."""
    return h / math.sin(math.radians(dep_deg))


def max_detect_range(h, dep_min_deg):
    """Khoảng ngang xa nhất mà tia nông nhất còn chạm đất."""
    return h / math.tan(math.radians(dep_min_deg))


def ground_gap(h, d, dep_step_deg):
    """Khoảng cách giữa hai điểm chạm đất của hai tia kề nhau ở khoảng ngang d."""
    return (d * d + h * h) / h * math.radians(dep_step_deg)


def shadow_length(h, depth, d):
    """Chiều dài đáy hố bị che khuất sau mép (cảm biến cao h, cách mép d, hố sâu `depth`)."""
    return depth * d / h


def safe_speed(detect_dist, latency, a, margin=0.5):
    d = detect_dist - margin
    if d <= 0:
        return 0.0
    return a * (-latency + math.sqrt(latency * latency + 2 * d / a))


def required_detect_range(v, latency, a, margin=0.5):
    return v * latency + v * v / (2 * a) + margin


def detect(ranges, deps, h, tol=0.15):
    """{chỉ số tia: 'missing' | 'far' | 'near'} cho các tia lệch khỏi tầm kỳ vọng trên đất phẳng."""
    out = {}
    for k, (r, dep) in enumerate(zip(ranges, deps)):
        e = expected_range(h, dep)
        if r is None:
            out[k] = "missing"
        elif r > e + tol:
            out[k] = "far"
        elif r < e - tol:
            out[k] = "near"
    return out


def dropoff_distance(ranges, deps, h, tol=0.15):
    """Khoảng ngang tới điểm chạm đất kỳ vọng của tia 'far'/'missing' gần nhất; None nếu không có."""
    a = detect(ranges, deps, h, tol)
    xs = [h / math.tan(math.radians(deps[k])) for k, v in a.items() if v in ("far", "missing")]
    return min(xs) if xs else None

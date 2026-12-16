"""LAB-02-06: lời giải tham khảo (chỉ xem sau khi bạn đã tự làm)."""
import math


def percentile(xs, p):
    s = sorted(xs)
    if len(s) == 1:
        return s[0]
    k = (len(s) - 1) * p / 100.0
    lo = int(math.floor(k))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def latency_stats(pairs):
    """pairs = [(t_stamp_đầu_vào, t_thời_điểm_đầu_ra)] → thống kê độ trễ (giây)."""
    lat = [out - inp for inp, out in pairs]
    if any(x < 0 for x in lat):
        raise ValueError('độ trễ âm: đồng hồ không đồng bộ hoặc ghép sai cặp')
    return {'n': len(lat), 'mean': sum(lat) / len(lat), 'p50': percentile(lat, 50), 'p95': percentile(lat, 95),
            'p99': percentile(lat, 99), 'max': max(lat)}


def rate_report(stamps, nominal_hz, gap_factor=1.5):
    s = sorted(stamps)
    period = 1.0 / nominal_hz
    gaps = [b - a for a, b in zip(s, s[1:])]
    big = [g for g in gaps if g > gap_factor * period]
    missing = sum(max(0, int(round(g / period)) - 1) for g in big)
    expected = len(s) + missing
    return {'mean_hz': (len(s) - 1) / (s[-1] - s[0]), 'n_gaps': len(big), 'max_gap': max(gaps),
            'drop_pct': 100.0 * missing / expected}


def trend_per_minute(t, y):
    """Độ dốc bình phương tối thiểu theo phút (đơn vị y / phút), t tính bằng giây."""
    n = len(t)
    mt, my = sum(t) / n, sum(y) / n
    num = sum((a - mt) * (b - my) for a, b in zip(t, y))
    den = sum((a - mt) ** 2 for a in t)
    return 60.0 * num / den


def leak_suspect(t, rss_mb, thresh_mb_per_min):
    return trend_per_minute(t, rss_mb) > thresh_mb_per_min

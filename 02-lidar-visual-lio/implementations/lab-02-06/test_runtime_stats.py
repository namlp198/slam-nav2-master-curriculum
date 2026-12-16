"""Đặc tả nghiệm thu LAB-02-06 (công cụ đo thời gian chạy). Bạn viết runtime_stats.py trong cùng thư mục.
Chạy: python3 test_runtime_stats.py -v"""
import random
import unittest

import runtime_stats as rs


class Percentile(unittest.TestCase):
    def test_linear_interpolation(self):
        xs = [1.0, 2.0, 3.0, 4.0, 5.0]
        self.assertAlmostEqual(rs.percentile(xs, 0), 1.0)
        self.assertAlmostEqual(rs.percentile(xs, 50), 3.0)
        self.assertAlmostEqual(rs.percentile(xs, 100), 5.0)
        self.assertAlmostEqual(rs.percentile(xs, 25), 2.0)
        self.assertAlmostEqual(rs.percentile(xs, 90), 4.6)

    def test_order_independent(self):
        xs = [5.0, 1.0, 4.0, 2.0, 3.0]
        self.assertAlmostEqual(rs.percentile(xs, 50), 3.0)


class Latency(unittest.TestCase):
    def test_tail_matters_more_than_mean(self):
        rng = random.Random(0)
        pairs = []
        for k in range(1000):
            lat = 0.04 + rng.random() * 0.01
            if k % 50 == 49:
                lat = 0.35                                    # 2% giật
            pairs.append((0.1 * k, 0.1 * k + lat))
        r = rs.latency_stats(pairs)
        self.assertLess(r['mean'], 0.06)
        self.assertLess(r['p50'], 0.05)
        self.assertGreater(r['p99'], 0.2)
        self.assertAlmostEqual(r['max'], 0.35, 9)
        self.assertEqual(r['n'], 1000)

    def test_rejects_negative_latency(self):
        with self.assertRaises(ValueError):
            rs.latency_stats([(1.0, 0.9)])                     # đầu ra "trước" đầu vào: lỗi đồng bộ/giờ


class RateReport(unittest.TestCase):
    def test_regular_stream(self):
        stamps = [0.1 * k for k in range(100)]
        r = rs.rate_report(stamps, 10.0)
        self.assertAlmostEqual(r['mean_hz'], 10.0, delta=0.02)
        self.assertEqual(r['n_gaps'], 0)
        self.assertAlmostEqual(r['drop_pct'], 0.0, 9)

    def test_detects_gaps_and_drops(self):
        stamps = [0.1 * k for k in range(100)]
        del stamps[40:43]                                      # mất 3 message liên tiếp
        del stamps[70]                                         # mất 1 message
        r = rs.rate_report(stamps, 10.0)
        self.assertEqual(r['n_gaps'], 2)
        self.assertAlmostEqual(r['max_gap'], 0.4, 9)
        self.assertAlmostEqual(r['drop_pct'], 100 * 4 / 100, delta=0.5)


class MemoryTrend(unittest.TestCase):
    def test_slope(self):
        t = [float(k) for k in range(0, 600, 10)]             # giây
        rss = [500.0 + 0.5 * x for x in t]                    # +0.5 MB/s = 30 MB/phút
        self.assertAlmostEqual(rs.trend_per_minute(t, rss), 30.0, 6)

    def test_leak_detector_ignores_noise(self):
        rng = random.Random(1)
        t = [float(k) for k in range(0, 1800, 5)]
        flat = [800.0 + rng.gauss(0, 3) for _ in t]
        leak = [800.0 + 0.05 * x + rng.gauss(0, 3) for x, _ in zip(t, flat)]   # 3 MB/phút
        self.assertFalse(rs.leak_suspect(t, flat, 1.0))
        self.assertTrue(rs.leak_suspect(t, leak, 1.0))


if __name__ == '__main__':
    unittest.main()

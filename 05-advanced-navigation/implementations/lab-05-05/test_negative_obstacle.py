"""Đặc tả nghiệm thu LAB-05-05. Bạn viết negative_obstacle.py. Chạy: python3 test_negative_obstacle.py -v"""
import math
import random
import unittest

import negative_obstacle as no
from sim_scan import scan, make_depressions

H = 0.6
DEPS = make_depressions(2.0, 40.0, 0.25)


class TestGeometry(unittest.TestCase):
    def test_expected_range(self):
        self.assertAlmostEqual(no.expected_range(0.6, 30.0), 1.2, places=9)

    def test_max_detect_range(self):
        self.assertAlmostEqual(no.max_detect_range(0.6, 2.0), 0.6 / math.tan(math.radians(2.0)), places=9)

    def test_ground_gap(self):
        g = no.ground_gap(0.6, 15.0, 0.25)
        self.assertAlmostEqual(g, (225 + 0.36) / 0.6 * math.radians(0.25), places=6)
        self.assertGreater(g, 1.5)
        self.assertLess(no.ground_gap(0.6, 3.0, 0.25), 0.1)

    def test_shadow(self):
        self.assertAlmostEqual(no.shadow_length(0.6, 0.5, 5.0), 0.5 * 5.0 / 0.6, places=9)

    def test_safe_speed(self):
        v = no.safe_speed(5.0, 0.2, 1.0, margin=0.5)
        self.assertAlmostEqual(v * 0.2 + v * v / 2.0, 4.5, places=6)
        self.assertEqual(no.safe_speed(0.4, 0.2, 1.0, margin=0.5), 0.0)

    def test_required_range_inverse_of_safe_speed(self):
        d = no.required_detect_range(1.5, 0.2, 1.0, margin=0.5)
        self.assertAlmostEqual(d, 1.5 * 0.2 + 1.5 ** 2 / 2 + 0.5, places=9)
        self.assertAlmostEqual(no.safe_speed(d, 0.2, 1.0, margin=0.5), 1.5, places=6)


class TestDetect(unittest.TestCase):
    def test_flat_has_no_anomaly(self):
        r = scan(0.0, H, DEPS, edge_x=100.0, width=1.0, depth=0.5)
        self.assertEqual(no.detect(r, DEPS, H), {})

    def test_drop_is_detected(self):
        r = scan(0.0, H, DEPS, edge_x=5.0, width=1.0, depth=0.5)
        a = no.detect(r, DEPS, H, tol=0.1)
        self.assertGreaterEqual(len(a), 2)
        self.assertTrue(all(v in ("far", "missing") for v in a.values()))

    def test_missing_returns(self):
        r = scan(0.0, H, DEPS, edge_x=5.0, width=30.0, depth=30.0, max_range=15.0)
        a = no.detect(r, DEPS, H, tol=0.1)
        self.assertIn("missing", a.values())

    def test_positive_obstacle_is_near(self):
        r = scan(0.0, H, DEPS, edge_x=100.0, width=1.0, depth=0.5)
        k = 40
        r[k] = no.expected_range(H, DEPS[k]) - 0.5
        self.assertEqual(no.detect(r, DEPS, H, tol=0.1)[k], "near")

    def test_noise_does_not_trigger_with_tolerance(self):
        rng = random.Random(3)
        r = scan(0.0, H, DEPS, edge_x=100.0, width=1.0, depth=0.5, noise=0.02, rng=rng)
        self.assertEqual(no.detect(r, DEPS, H, tol=0.15), {})

    def test_drop_distance_estimate(self):
        r = scan(0.0, H, DEPS, edge_x=5.0, width=1.0, depth=0.5)
        d = no.dropoff_distance(r, DEPS, H, tol=0.1)
        self.assertAlmostEqual(d, 5.0, delta=0.5)
        self.assertGreaterEqual(d, 5.0 - 1e-6)    # chỉ thấy tia rơi vào hố → không gần hơn mép

    def test_no_drop_returns_none(self):
        r = scan(0.0, H, DEPS, edge_x=100.0, width=1.0, depth=0.5)
        self.assertIsNone(no.dropoff_distance(r, DEPS, H))

    def test_out_of_range_edge_not_seen(self):
        r = scan(0.0, H, DEPS, edge_x=18.0, width=1.0, depth=0.5)   # xa hơn max_detect_range (17.2 m)
        self.assertEqual(no.detect(r, DEPS, H, tol=0.1), {})

    def test_first_detection_range(self):
        def rng_at(d):
            r = scan(0.0, H, DEPS, edge_x=d, width=1.0, depth=0.5)
            return no.dropoff_distance(r, DEPS, H, tol=0.1)
        far_hit = max((d for d in [x * 0.5 for x in range(10, 36)] if rng_at(d) is not None), default=None)
        self.assertIsNotNone(far_hit)
        self.assertLess(far_hit, no.max_detect_range(H, 2.0))
        self.assertGreater(far_hit, 5.0)


if __name__ == "__main__":
    unittest.main()

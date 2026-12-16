"""Đặc tả nghiệm thu LAB-04-09 ☆. Bạn viết handover.py. Chạy: python3 test_handover.py -v"""
import math
import random
import unittest

import handover as ho

ZONE = [(0, 0), (20, 0), (20, 10), (0, 10)]
I2 = [[0.04, 0.0], [0.0, 0.04]]


class GeoRef(unittest.TestCase):
    def test_recovers_similarity(self):
        T = (1.0, 0.7, 500000.0, 2300000.0)
        src = [(0, 0), (10, 0), (10, 8), (0, 8), (5, 4)]
        dst = [ho.apply_similarity(T, p) for p in src]
        fit = ho.fit_similarity_2d(src, dst)
        for a, b in zip(fit, T):
            self.assertAlmostEqual(a, b, places=6)
        self.assertLess(max(ho.residuals(fit, src, dst)), 1e-6)

    def test_scale_detects_wrong_map_scale(self):
        src = [(0, 0), (10, 0), (10, 8), (0, 8)]
        dst = [(1.02 * x, 1.02 * y) for x, y in src]
        self.assertAlmostEqual(ho.fit_similarity_2d(src, dst)[0], 1.02, places=6)

    def test_noisy_anchors_residual_reports_error(self):
        rng = random.Random(1)
        src = [(0, 0), (30, 0), (30, 20), (0, 20), (15, 10)]
        dst = [(x + rng.gauss(0, 0.05), y + rng.gauss(0, 0.05)) for x, y in src]
        fit = ho.fit_similarity_2d(src, dst)
        self.assertLess(max(ho.residuals(fit, src, dst)), 0.15)


class Consistency(unittest.TestCase):
    def test_d2(self):
        self.assertAlmostEqual(ho.consistency_d2((0, 0), I2, (0.4, 0), I2), 0.16 / 0.08)
        self.assertAlmostEqual(ho.consistency_d2((0, 0), I2, (0, 0), I2), 0.0)

    def test_covariance_widens_gate(self):
        big = [[1.0, 0.0], [0.0, 1.0]]
        self.assertLess(ho.consistency_d2((0, 0), big, (1.0, 0), big), ho.consistency_d2((0, 0), I2, (1.0, 0), I2))

    def test_point_in_polygon(self):
        self.assertTrue(ho.point_in_polygon((5, 5), ZONE))
        self.assertFalse(ho.point_in_polygon((25, 5), ZONE))


class Fsm(unittest.TestCase):
    def test_enter_building_with_consistent_estimates(self):
        h = ho.Handover(ZONE, gate=9.21, n_ok=5, timeout=10.0)
        self.assertEqual(h.update(0, (-5, 5), 0.5), ho.OUTDOOR)
        self.assertEqual(h.update(1, (2, 5), 0.5), ho.TRANSITION)
        for k in range(2, 6):
            self.assertEqual(h.update(k, (3 + k, 5), 0.5), ho.TRANSITION)       # chưa đủ 5 lần
        self.assertEqual(h.update(6, (9, 5), 0.5), ho.INDOOR)

    def test_inconsistent_blocks_and_flags(self):
        h = ho.Handover(ZONE, n_ok=5, timeout=10.0)
        h.update(0, (2, 5), 0.5)
        s = None
        for k in range(1, 15):
            s = h.update(k, (3 + 0.2 * k, 5), 50.0)                              # hai ước lượng lệch nhau
        self.assertEqual(s, ho.OUTDOOR)
        self.assertTrue(h.blocked)

    def test_flapping_estimates_reset_counter(self):
        h = ho.Handover(ZONE, n_ok=5, timeout=30.0)
        h.update(0, (2, 5), 0.5)
        for k in range(1, 5):
            h.update(k, (3, 5), 0.5)
        h.update(5, (3, 5), 40.0)                                                # một lần xấu: đếm lại
        self.assertEqual(h.update(6, (3, 5), 0.5), ho.TRANSITION)

    def test_exit_building(self):
        h = ho.Handover(ZONE, n_ok=3, timeout=10.0)
        h.state = ho.INDOOR
        self.assertEqual(h.update(0, (10, 5), 0.5), ho.INDOOR)
        self.assertEqual(h.update(1, (25, 5), 0.5), ho.TRANSITION)
        h.update(2, (26, 5), 0.5)
        h.update(3, (27, 5), 0.5)
        self.assertEqual(h.update(4, (28, 5), 0.5), ho.OUTDOOR)

    def test_turning_back_cancels(self):
        h = ho.Handover(ZONE, n_ok=5, timeout=3.0)
        h.update(0, (2, 5), 50.0)
        self.assertEqual(h.update(1, (-3, 5), 50.0), ho.TRANSITION)
        self.assertEqual(h.update(5, (-4, 5), 50.0), ho.OUTDOOR)
        self.assertFalse(h.blocked)


if __name__ == "__main__":
    unittest.main()

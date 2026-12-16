"""Đặc tả nghiệm thu LAB-04-01. Bạn viết odom_calib.py trong cùng thư mục (dùng sim_odom.py có sẵn).
Chạy: python3 test_odom_calib.py -v"""
import math
import random
import unittest

import odom_calib as oc
import sim_odom as so

L, B = 4.0, 0.4


def truth_cal(Ed, Eb):
    sl = 2.0 / (1.0 + Ed)
    return sl, Ed * sl, Eb * B


class Simulator(unittest.TestCase):
    def test_perfect_robot_closes_square(self):
        for d in (1, -1):
            ex, ey, eyaw = so.simulate_square(L, d)
            self.assertLess(math.hypot(ex, ey), 1e-9)
            self.assertLess(abs(eyaw), 1e-9)

    def test_known_errors(self):
        ex, ey, _ = so.simulate_square(L, +1, 1.01, 0.98)
        self.assertAlmostEqual(ex, 1.2074, delta=2e-3)
        self.assertAlmostEqual(ey, -0.7139, delta=2e-3)
        ex, ey, _ = so.simulate_square(L, -1, 1.01, 0.98)
        self.assertAlmostEqual(ex, -0.4783, delta=2e-3)

    def test_type_a_symmetric_type_b_antisymmetric(self):
        a1 = so.simulate_square(L, +1, 1.0, 0.97)[0]
        a2 = so.simulate_square(L, -1, 1.0, 0.97)[0]
        self.assertAlmostEqual(a1, a2, places=9)                  # sai số vệt bánh: cùng dấu ở CW và CCW
        b1 = so.simulate_square(L, +1, 1.002, 1.0)[0]
        b2 = so.simulate_square(L, -1, 1.002, 1.0)[0]
        self.assertLess(b1 * b2, 0.0)                               # sai số đường kính: trái dấu giữa CW và CCW
        self.assertAlmostEqual(b1, -b2, delta=0.1 * abs(b1))


class ClosedForm(unittest.TestCase):
    def test_small_errors_recovered_first_order(self):
        Ed, Eb = 1.002, 0.999
        cw = [so.simulate_square(L, -1, Ed, Eb)]
        ccw = [so.simulate_square(L, +1, Ed, Eb)]
        ed, eb = oc.umbmark(cw, ccw, L, B)
        self.assertAlmostEqual(ed, Ed, delta=6e-4)
        self.assertAlmostEqual(eb, Eb, delta=6e-4)

    def test_centroid(self):
        self.assertEqual(oc.centroid([(1.0, 2.0, 0), (3.0, 4.0, 0)]), (2.0, 3.0))

    def test_pure_track_error_gives_ed_one(self):
        cw = [so.simulate_square(L, -1, 1.0, 0.97)]
        ccw = [so.simulate_square(L, +1, 1.0, 0.97)]
        ed, eb = oc.umbmark(cw, ccw, L, B)
        self.assertAlmostEqual(ed, 1.0, places=6)
        self.assertLess(eb, 1.0)

    def test_apply_calibration(self):
        sl, sr, b = oc.apply_calibration(1.01, 0.98, B)
        self.assertAlmostEqual(sl, 2 / 2.01)
        self.assertAlmostEqual(sr, 1.01 * 2 / 2.01)
        self.assertAlmostEqual(b, 0.392)
        self.assertAlmostEqual((sl + sr) / 2, 1.0)                  # bán kính trung bình giữ nguyên


class Iterative(unittest.TestCase):
    def test_converges_to_truth_noise_free(self):
        for Ed, Eb in [(1.01, 0.98), (0.99, 1.02), (1.02, 1.0), (1.0, 0.97), (1.03, 0.95)]:
            run = lambda d, cal: so.simulate_square(L, d, Ed, Eb, cal=cal)
            cal = oc.calibrate(run, L, B, iterations=5)
            tl, tr, tb = truth_cal(Ed, Eb)
            self.assertAlmostEqual(cal[0], tl, delta=2e-4, msg=(Ed, Eb))
            self.assertAlmostEqual(cal[1], tr, delta=2e-4)
            self.assertAlmostEqual(cal[2], tb, delta=2e-4)
            for d in (1, -1):
                ex, ey, _ = run(d, cal)
                self.assertLess(math.hypot(ex, ey), 0.005, msg=(Ed, Eb, d))

    def test_single_pass_helps_but_not_enough(self):
        Ed, Eb = 1.03, 0.95
        run = lambda d, cal: so.simulate_square(L, d, Ed, Eb, cal=cal)
        before = max(math.hypot(*run(d, None)[:2]) for d in (1, -1))
        one = oc.calibrate(run, L, B, iterations=1)
        after = max(math.hypot(*run(d, one)[:2]) for d in (1, -1))
        self.assertLess(after, before)
        self.assertGreater(after, 0.1)                              # một vòng bậc nhất chưa đủ khi sai số lớn

    def test_with_noise_reduces_error_tenfold(self):
        rng = random.Random(3)
        run = lambda d, cal: so.simulate_square(L, d, 1.01, 0.98, cal=cal, noise=0.02, rng=rng)
        before = sum(math.hypot(*so.simulate_square(L, d, 1.01, 0.98)[:2]) for d in (1, -1)) / 2
        cal = oc.calibrate(run, L, B, iterations=4, runs_per_direction=5)
        after = sum(math.hypot(*run(d, cal)[:2]) for d in (1, -1) for _ in range(5)) / 10
        self.assertLess(after, before / 8.0)


class Others(unittest.TestCase):
    def test_effective_track_skid(self):
        # quay 360°: Δr−Δl đo bằng encoder = 0.4·2π·1.5 → vệt hiệu dụng 0.6 (χ = 1.5)
        dr, dl = 0.4 * 1.5 * math.pi, -0.4 * 1.5 * math.pi
        self.assertAlmostEqual(oc.effective_track(dr, dl, 2 * math.pi), 0.6)
        self.assertAlmostEqual(oc.effective_track(dr, dl, 2 * math.pi) / 0.4, 1.5)

    def test_scale_factor(self):
        self.assertAlmostEqual(oc.scale_factor(9.8, 10.0), 10.0 / 9.8)

    def test_drift_percent(self):
        self.assertAlmostEqual(oc.drift_percent(0.5, 100.0), 0.5)

    def test_variance_growth_fit(self):
        rng = random.Random(5)
        q = 4e-4
        ds = [rng.uniform(5, 100) for _ in range(4000)]
        es = [rng.gauss(0, math.sqrt(q * d)) for d in ds]
        self.assertAlmostEqual(oc.fit_variance_growth(ds, es), q, delta=0.08 * q)

    def test_covariance_at(self):
        c = oc.covariance_at(50.0, 4e-4, 9e-4, 1e-5)
        self.assertAlmostEqual(c[0][0], 0.02)
        self.assertAlmostEqual(c[1][1], 0.045)
        self.assertAlmostEqual(c[2][2], 5e-4)
        self.assertEqual(c[0][1], 0.0)
        # σ_x ở 100 m: sqrt(4e-4·100) = 0.2 m
        self.assertAlmostEqual(math.sqrt(oc.covariance_at(100.0, 4e-4, 9e-4, 1e-5)[0][0]), 0.2)


if __name__ == "__main__":
    unittest.main()

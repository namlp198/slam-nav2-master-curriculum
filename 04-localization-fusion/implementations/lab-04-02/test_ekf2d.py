"""Đặc tả nghiệm thu LAB-04-02. Bạn viết ekf2d.py (cùng thư mục; dùng sim_fusion.py và mini_linalg của M01).
Chạy: PYTHONPATH=../../../01-estimation-slam-math/implementations/common python3 test_ekf2d.py -v"""
import math
import unittest

import ekf2d as k
import sim_fusion as s


def new():
    P = [[0.0] * 5 for _ in range(5)]
    for i, v in enumerate([0.01, 0.01, 0.01, 0.1, 0.1]):
        P[i][i] = v
    return k.EKF2D([0, 0, 0, 1.0, 0.0], P)


def rms(a):
    return math.sqrt(sum(x * x for x in a) / len(a))


class Basics(unittest.TestCase):
    def test_chi2_table(self):
        self.assertAlmostEqual(k.CHI2[2][1], 9.21, places=2)
        self.assertAlmostEqual(k.CHI2[1][0], 3.841, places=3)

    def test_wrap(self):
        self.assertAlmostEqual(k.wrap(3 * math.pi / 2), -math.pi / 2)

    def test_mahalanobis(self):
        self.assertAlmostEqual(k.mahalanobis2([3.0, 4.0], [[1.0, 0.0], [0.0, 4.0]]), 9.0 + 4.0)

    def test_predict_straight(self):
        e = new()
        e.x = [0, 0, 0, 1.0, 0.0]
        e.predict(2.0)
        self.assertAlmostEqual(e.x[0], 2.0)
        self.assertGreater(e.P[0][0], 0.01)

    def test_predict_turn_midpoint(self):
        e = new()
        e.x = [0, 0, 0, 1.0, math.pi / 2]
        e.predict(1.0)
        self.assertAlmostEqual(e.x[2], math.pi / 2)
        self.assertAlmostEqual(e.x[0], math.cos(math.pi / 4), places=9)

    def test_update_shrinks_covariance_and_symmetric(self):
        e = new()
        p0 = e.P[3][3]
        ok, _ = e.update(["v"], [1.2], [[0.01]])
        self.assertTrue(ok)
        self.assertLess(e.P[3][3], p0)
        self.assertGreater(e.x[3], 1.0)
        for i in range(5):
            for j in range(5):
                self.assertAlmostEqual(e.P[i][j], e.P[j][i], places=12)

    def test_yaw_innovation_wraps(self):
        e = new()
        e.x[2] = math.pi - 0.05
        e.update(["yaw"], [-math.pi + 0.05], [[1e-4]])
        self.assertAlmostEqual(abs(e.x[2]), math.pi, delta=0.06)       # đi qua ±π, không quay ngược 2π


class Gating(unittest.TestCase):
    def test_outlier_rejected_inlier_accepted(self):
        e = new()
        ok, d2 = e.update_position(0.05, -0.05, 0.0025, gate=k.CHI2[2][1])
        self.assertTrue(ok)
        e2 = new()
        ok, d2 = e2.update_position(6.0, -6.0, 0.0025, gate=k.CHI2[2][1])
        self.assertFalse(ok)
        self.assertGreater(d2, 9.21)
        self.assertEqual(e2.x[0], 0.0)
        self.assertEqual(e2.rejected, 1)


class Fusion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = s.make_run(1)

    def test_odom_alone_fails_with_skid_slip(self):
        r = s.replay(new(), self.data, dict(use_gyro=False))
        self.assertGreater(rms(r["pos_err"]), 3.0)
        self.assertGreater(math.degrees(rms(r["yaw_err"])), 15.0)

    def test_gyro_fixes_yaw(self):
        r = s.replay(new(), self.data, dict(r_odom_w=1.0))
        self.assertLess(rms(r["pos_err"]), 1.0)
        self.assertLess(math.degrees(rms(r["yaw_err"])), 5.0)

    def test_overconfident_odom_yaw_hurts(self):
        good = s.replay(new(), self.data, dict(r_odom_w=1.0))
        bad = s.replay(new(), self.data, dict(r_odom_w=1e-6, r_gyro=1e-2))
        self.assertGreater(rms(bad["pos_err"]), 3.0 * rms(good["pos_err"]))

    def test_gnss_bounds_error(self):
        r = s.replay(new(), self.data, dict(r_odom_w=1.0, use_gnss=True, gate=k.CHI2[2][1]))
        self.assertLess(rms(r["pos_err"]), 0.3)

    def test_gating_survives_gnss_jump(self):
        run = s.make_run(1, outliers=[(20, 6, -6)])
        ungated = s.replay(new(), run, dict(r_odom_w=1.0, use_gnss=True))
        gated = s.replay(new(), run, dict(r_odom_w=1.0, use_gnss=True, gate=k.CHI2[2][1]))
        self.assertGreater(max(ungated["pos_err"]), 2.0)
        self.assertLess(max(gated["pos_err"]), 0.5)
        self.assertGreaterEqual(gated["rejected"], 1)


if __name__ == "__main__":
    unittest.main()

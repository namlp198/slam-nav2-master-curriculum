"""Đặc tả nghiệm thu LAB-01-03. Bạn viết eskf.py trong cùng thư mục (cần: propagate, jacobian_F, EKF, ESKF,
nees, nis, run — xem bài lab); chạy: python3 test_eskf.py -v   (mất ~30–60 s)"""
import math
import unittest

import eskf as f
import sim_imu_pos as sm

SEEDS = range(100, 120)


class Jac(unittest.TestCase):
    def test_jacobian_matches_finite_difference(self):
        x = [1.0, -2.0, 0.8, 0.3, 0.7, 0.02]
        wm, am, dt = 0.3, (0.5, -0.2), 0.02
        F = f.jacobian_F(x, wm, am, dt)
        eps = 1e-6
        for j in range(6):
            xp, xm = list(x), list(x)
            xp[j] += eps
            xm[j] -= eps
            a, b = f.propagate(xp, wm, am, dt), f.propagate(xm, wm, am, dt)
            for i in range(6):
                self.assertAlmostEqual(F[i][j], (a[i] - b[i]) / (2 * eps), delta=1e-6, msg=f"F[{i}][{j}]")

    def test_propagate_rest(self):
        # đứng yên: v = 0, lực riêng 0, gyro chỉ đọc bias → trạng thái không đổi
        x = [1.0, 2.0, 0.0, 0.0, 0.5, 0.03]
        y = f.propagate(x, 0.03, (0.0, 0.0), 0.02)
        for a, b in zip(x, y):
            self.assertAlmostEqual(a, b, 12)


class Stats(unittest.TestCase):
    def test_nees_nis_formula(self):
        self.assertAlmostEqual(f.nees([1.0, 2.0], [[1.0, 0.0], [0.0, 4.0]]), 2.0, 9)
        self.assertAlmostEqual(f.nis([2.0, 0.0], [[4.0, 0.0], [0.0, 1.0]]), 1.0, 9)


def mean_nees(cls, q_scale, seeds):
    acc, nis = None, []
    for s in seeds:
        ne, ni, _ = f.run(cls, sm.simulate(s), q_scale)
        acc = ne if acc is None else [a + b for a, b in zip(acc, ne)]
        nis += ni
    acc = [a / len(seeds) for a in acc]
    k0 = int(5.0 / 0.02)
    return sum(acc[k0:]) / len(acc[k0:]), sum(nis) / len(nis)


class Consistency(unittest.TestCase):
    def test_both_filters_consistent(self):
        for cls in (f.EKF, f.ESKF):
            ne, ni = mean_nees(cls, 1.0, SEEDS)
            self.assertTrue(4.0 < ne < 9.0, f"{cls.__name__}: NEES trung bình {ne:.2f}, kỳ vọng ≈ 6")
            self.assertTrue(1.7 < ni < 2.4, f"{cls.__name__}: NIS trung bình {ni:.2f}, kỳ vọng ≈ 2")

    def test_overconfident_when_Q_too_small(self):
        ne, _ = mean_nees(f.ESKF, 0.1, range(100, 110))
        self.assertGreater(ne, 20.0)

    def test_ekf_and_eskf_agree_in_2d(self):
        sim = sm.simulate(7)
        _, _, a = f.run(f.EKF, sim)
        _, _, b = f.run(f.ESKF, sim)
        for u, v in zip(a.x, b.x):
            self.assertAlmostEqual(u, v, delta=5e-3)
        for i in range(6):
            self.assertAlmostEqual(a.P[i][i], b.P[i][i], delta=1e-3 * max(1.0, a.P[i][i]))

    def test_accuracy_better_than_raw_position(self):
        sim = sm.simulate(11)
        _, _, flt = f.run(f.ESKF, sim)
        t = sim["truth"][-1]
        err = math.hypot(flt.x[0] - t[0], flt.x[1] - t[1])
        self.assertLess(err, 0.5)          # σ đo vị trí là 0.5 m mỗi trục; bộ lọc phải tốt hơn
        self.assertLess(abs(f.wrap(flt.x[4] - t[4])), 0.2)


if __name__ == "__main__":
    unittest.main()

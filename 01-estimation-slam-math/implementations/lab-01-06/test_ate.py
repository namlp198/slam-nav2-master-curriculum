"""Đặc tả nghiệm thu LAB-01-06. Bạn viết ate.py trong cùng thư mục; chạy: python3 test_ate.py -v

Phần thí nghiệm cuối dùng posegraph.py của LAB-01-05 của bạn (hoặc bản tham khảo qua PYTHONPATH) và
sim_posegraph.py trong ../lab-01-05.
"""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab-01-05"))

import ate
import posegraph as pg
import sim_posegraph as sm


def line(n, step=1.0):
    return [(i * step, 0.0, 0.0) for i in range(n)]


class Metrics(unittest.TestCase):
    def test_ate_invariant_to_rigid_transform(self):
        gt = [(math.cos(0.3 * i) * 5, math.sin(0.3 * i) * 5, 0.3 * i + math.pi / 2) for i in range(30)]
        c, s = math.cos(0.7), math.sin(0.7)
        est = [(c * x - s * y + 3.0, s * x + c * y - 2.0, a + 0.7) for x, y, a in gt]
        self.assertAlmostEqual(ate.ate_rmse(est, gt), 0.0, 9)
        self.assertGreater(ate.ate_rmse(est, gt, align=False), 1.0)

    def test_ate_known_value(self):
        gt = line(8)
        sgn = [1, -1, -1, 1, 1, -1, -1, 1]      # trung bình 0 và trực giao với x ⇒ căn chỉnh không làm giảm sai số
        est = [(x, 0.1 * s, 0.0) for (x, _, _), s in zip(gt, sgn)]
        self.assertAlmostEqual(ate.ate_rmse(est, gt), 0.1, 9)
        shifted = [(x + 1.0, y, 0.0) for x, y, _ in gt]
        self.assertAlmostEqual(ate.ate_rmse(shifted, gt, align=False), 1.0, 9)
        self.assertAlmostEqual(ate.ate_rmse(shifted, gt, align=True), 0.0, 9)

    def test_rpe(self):
        gt = line(30)
        est = line(30, step=1.01)
        self.assertAlmostEqual(ate.rpe_trans(est, gt, 1), 0.01, 9)
        self.assertAlmostEqual(ate.rpe_trans(est, gt, 5), 0.05, 9)
        self.assertAlmostEqual(ate.rpe_trans(gt, gt, 3), 0.0, 9)

    def test_drift_percent_and_length(self):
        gt = line(11)
        est = [(x * 1.02, 0.0, 0.0) for x, _, _ in gt]
        self.assertAlmostEqual(ate.path_length(gt), 10.0, 9)
        self.assertAlmostEqual(ate.drift_percent(est, gt), 2.0, 9)


class Experiment(unittest.TestCase):
    def test_drift_grows_and_loop_closure_fixes_it(self):
        ratios = []
        for seed in range(3):
            d = sm.make_dataset(seed, bias_th=0.01, wrong_lc=False)
            curve = ate.ate_vs_length(d["odom"], d["truth"])
            self.assertGreater(curve[-1][1], curve[0][1])                       # trôi tăng theo quãng đường
            X, _ = pg.optimize(d["odom"], d["edges"])
            a_odom = ate.ate_rmse(d["odom"], d["truth"])
            a_opt = ate.ate_rmse(X, d["truth"])
            ratios.append(a_opt / a_odom)
            self.assertLess(ate.drift_percent(X, d["truth"]), ate.drift_percent(d["odom"], d["truth"]))
        self.assertLess(max(ratios), 0.7)


if __name__ == "__main__":
    unittest.main()

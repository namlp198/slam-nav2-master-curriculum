"""Đặc tả nghiệm thu LAB-01-05. Bạn viết posegraph.py trong cùng thư mục; chạy: python3 test_posegraph.py -v

Hàm cần có: error, jacobians, huber_weight, cauchy_weight, chi2_edges, cost, optimize (xem bài lab).
"""
import math
import unittest

import posegraph as pg
import sim_posegraph as sm


def ate(est, gt):
    """ATE sau căn chỉnh cứng 2D (Kabsch) — viết lại ngắn trong test để lab 01-05 độc lập với 01-06."""
    n = len(est)
    pc = [sum(p[i] for p in est) / n for i in (0, 1)]
    qc = [sum(p[i] for p in gt) / n for i in (0, 1)]
    h11 = h12 = h21 = h22 = 0.0
    for p, q in zip(est, gt):
        px, py, qx, qy = p[0] - pc[0], p[1] - pc[1], q[0] - qc[0], q[1] - qc[1]
        h11 += px * qx
        h12 += px * qy
        h21 += py * qx
        h22 += py * qy
    th = math.atan2(h12 - h21, h11 + h22)
    c, s = math.cos(th), math.sin(th)
    t = (qc[0] - (c * pc[0] - s * pc[1]), qc[1] - (s * pc[0] + c * pc[1]))
    se = 0.0
    for p, q in zip(est, gt):
        x, y = c * p[0] - s * p[1] + t[0], s * p[0] + c * p[1] + t[1]
        se += (x - q[0]) ** 2 + (y - q[1]) ** 2
    return math.sqrt(se / n)


class Residual(unittest.TestCase):
    def test_error_zero_for_consistent_edge(self):
        Xi, Xj = (1.0, 2.0, 0.3), (2.5, 3.0, 1.1)
        Z = sm.se2_mul(sm.se2_inv(Xi), Xj)
        for a in pg.error(Xi, Xj, Z):
            self.assertAlmostEqual(a, 0.0, 9)

    def test_error_wraps_angle(self):
        e = pg.error((0.0, 0.0, 3.1), (0.0, 0.0, -3.1), (0.0, 0.0, 0.0))
        self.assertAlmostEqual(e[2], 2 * math.pi - 6.2, 9)

    def test_jacobians_match_finite_difference(self):
        Xi, Xj, Z = (1.0, 2.0, 0.3), (2.5, 3.0, 1.1), (1.2, 0.4, 0.7)
        Ji, Jj = pg.jacobians(Xi, Xj, Z)
        eps = 1e-6
        for J, which in ((Ji, 0), (Jj, 1)):
            for c in range(3):
                a, b = [list(Xi), list(Xj)], [list(Xi), list(Xj)]
                a[which][c] += eps
                b[which][c] -= eps
                ea, eb = pg.error(a[0], a[1], Z), pg.error(b[0], b[1], Z)
                for r in range(3):
                    self.assertAlmostEqual(J[r][c], (ea[r] - eb[r]) / (2 * eps), delta=1e-6, msg=f"J{which}[{r}][{c}]")


class Weights(unittest.TestCase):
    def test_huber_cauchy(self):
        self.assertEqual(pg.huber_weight(0.5, 1.0), 1.0)
        self.assertAlmostEqual(pg.huber_weight(2.0, 1.0), 0.5, 9)
        self.assertAlmostEqual(pg.huber_weight(10.0, 1.0), 0.1, 9)
        self.assertAlmostEqual(pg.cauchy_weight(1.0, 1.0), 0.5, 9)
        self.assertLess(pg.cauchy_weight(10.0, 1.0), 0.02)


class Optimize(unittest.TestCase):
    def test_exact_edges_recover_truth(self):
        d = sm.make_dataset(0, wrong_lc=False)
        gt = d["truth"]
        edges = []
        for e in d["edges"]:
            z = sm.se2_mul(sm.se2_inv(gt[e["i"]]), gt[e["j"]])
            edges.append(dict(e, z=z))
        init = [(x + 0.2 * math.sin(k), y + 0.15 * math.cos(k), th + 0.05) for k, (x, y, th) in enumerate(gt)]
        init[0] = gt[0]
        X, hist = pg.optimize(init, edges, iters=40)
        self.assertLess(hist[-1], 1e-6)
        self.assertLess(ate(X, gt), 1e-4)

    def test_cost_decreases(self):
        d = sm.make_dataset(1, wrong_lc=False)
        X, hist = pg.optimize(d["odom"], d["edges"])
        self.assertLess(hist[-1], pg.cost(d["odom"], d["edges"]))

    def test_loop_closure_reduces_drift(self):
        for seed in range(3):
            d = sm.make_dataset(seed, wrong_lc=False)
            X, _ = pg.optimize(d["odom"], d["edges"])
            self.assertLess(ate(X, d["truth"]), 0.75 * ate(d["odom"], d["truth"]), f"seed {seed}")
            # điểm cuối phải "đóng vòng": nút 4*n_side trùng nút 0
            k = 4 * d["n_side"]
            self.assertLess(math.hypot(X[k][0] - X[0][0], X[k][1] - X[0][1]), 0.15)

    def test_wrong_loop_closure_breaks_plain_ls(self):
        d = sm.make_dataset(0, wrong_lc=True)
        good = [e for e in d["edges"] if e["kind"] != "wrong"]
        a_good = ate(pg.optimize(d["odom"], good)[0], d["truth"])
        a_plain = ate(pg.optimize(d["odom"], d["edges"])[0], d["truth"])
        self.assertGreater(a_plain, 5 * a_good)                 # bản đồ bị bẻ cong

    def test_robust_kernel_rescues(self):
        for seed in range(3):
            d = sm.make_dataset(seed, wrong_lc=True)
            good = [e for e in d["edges"] if e["kind"] != "wrong"]
            a_good = ate(pg.optimize(d["odom"], good)[0], d["truth"])
            a_plain = ate(pg.optimize(d["odom"], d["edges"])[0], d["truth"])
            for rb in ("huber", "cauchy"):
                X, _ = pg.optimize(d["odom"], d["edges"], robust=rb, k=1.0)
                a = ate(X, d["truth"])
                self.assertLess(a, 0.3 * a_plain, f"{rb} seed {seed}")
                self.assertLess(a, 2.0 * a_good + 0.05, f"{rb} seed {seed}")
            # cạnh sai vẫn có d² rất lớn sau tối ưu robust: đây là dấu hiệu để phát hiện nó
            c2 = pg.chi2_edges(X, d["edges"])
            self.assertEqual(max(range(len(c2)), key=lambda i: c2[i]), len(c2) - 1)


if __name__ == "__main__":
    unittest.main()

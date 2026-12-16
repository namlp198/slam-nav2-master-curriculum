"""Đặc tả nghiệm thu LAB-01-02. Bạn viết bayes.py trong cùng thư mục; chạy: python3 test_bayes.py -v"""
import math
import random
import unittest

import bayes as b


class Hist(unittest.TestCase):
    def test_correct_uniform(self):
        bel = [0.2] * 5
        world = [1, 0, 0, 1, 0]
        out = b.hist_correct(bel, world, z=1, p_hit=0.6, p_miss=0.2)
        for got, want in zip(out, [1 / 3, 1 / 9, 1 / 9, 1 / 3, 1 / 9]):
            self.assertAlmostEqual(got, want, 9)
        self.assertAlmostEqual(sum(out), 1.0, 9)

    def test_predict_circular(self):
        bel = [0, 0, 1.0, 0, 0]
        out = b.hist_predict(bel, shift=1, p_exact=0.8, p_under=0.1, p_over=0.1)
        # đi 1 ô: đúng → ô 3 (0.8); thiếu (đi 0) → ô 2 (0.1); quá (đi 2) → ô 4 (0.1)
        for got, want in zip(out, [0, 0, 0.1, 0.8, 0.1]):
            self.assertAlmostEqual(got, want, 9)
        out = b.hist_predict([0, 0, 0, 0, 1.0], shift=1, p_exact=0.8, p_under=0.1, p_over=0.1)
        for got, want in zip(out, [0.8, 0.1, 0, 0, 0.1]):    # vòng tròn
            self.assertAlmostEqual(got, want, 9)

    def test_localization_converges(self):
        world = [1, 0, 0, 1, 0, 0, 0, 1, 0, 0]
        bel = [1 / 10] * 10
        pos = 0
        for _ in range(8):
            bel = b.hist_correct(bel, world, world[pos], 0.8, 0.1)
            bel = b.hist_predict(bel, 1, 0.8, 0.1, 0.1)
            pos = (pos + 1) % 10
        self.assertEqual(max(range(10), key=lambda i: bel[i]), pos)
        self.assertGreater(max(bel), 0.5)


class Kalman1D(unittest.TestCase):
    def test_lesson_example(self):
        x, P, K = b.kf_step(0.0, 1.0, u=1.0, z=1.4, F=1.0, Q=0.1, H=1.0, R=0.5)
        self.assertAlmostEqual(K, 0.6875, 9)
        self.assertAlmostEqual(x, 1.275, 9)
        self.assertAlmostEqual(P, 0.34375, 9)

    def test_small_R_trusts_measurement(self):
        x, P, K = b.kf_step(0.0, 1.0, u=1.0, z=1.4, F=1.0, Q=0.1, H=1.0, R=0.05)
        self.assertGreater(K, 0.95)
        self.assertAlmostEqual(x, 1.4, delta=0.03)


class Resample(unittest.TestCase):
    def test_ess(self):
        self.assertAlmostEqual(b.ess([0.7, 0.2, 0.1]), 1 / 0.54, 9)       # 1.85
        self.assertAlmostEqual(b.ess([0.9, 0.05, 0.05]), 1 / 0.815, 9)    # 1.23
        self.assertAlmostEqual(b.ess([0.25] * 4), 4.0, 9)

    def test_systematic(self):
        self.assertEqual(b.systematic_resample([0.5, 0.4, 0.1], u=0.1), [0, 0, 1])
        self.assertEqual(b.systematic_resample([0.25] * 4, u=0.05), [0, 1, 2, 3])
        # số hạt bảo toàn, chỉ số trong khoảng
        idx = b.systematic_resample([0.1, 0.2, 0.3, 0.4], u=0.2)
        self.assertEqual(len(idx), 4)
        self.assertEqual(idx, sorted(idx))

    def test_expected_counts(self):
        w = [0.6, 0.3, 0.1]
        counts = [0, 0, 0]
        rng = random.Random(1)
        for _ in range(2000):
            for i in b.systematic_resample(w, rng.random() / 3):
                counts[i] += 1
        total = sum(counts)
        for c, wi in zip(counts, w):
            self.assertAlmostEqual(c / total, wi, delta=0.02)


def run_pf(n, seed, steps=60):
    rng = random.Random(seed)
    lm = [(5.0, 0.0), (0.0, 5.0), (-5.0, -2.0)]
    pf = b.ParticleFilter(lm, n, rng, sigma_r=0.2, noise_v=0.05, noise_w=0.03,
                          init_box=(-6.0, 6.0, -6.0, 6.0))
    x, y, th = 0.0, 0.0, 0.0
    dt = 0.5
    for _ in range(steps):
        v, w = 1.0, 0.3
        th += w * dt
        x += v * math.cos(th) * dt
        y += v * math.sin(th) * dt
        pf.predict(v, w, dt)
        ranges = [math.hypot(x - lx, y - ly) + rng.gauss(0, 0.2) for lx, ly in lm]
        pf.update(ranges)
    ex, ey, _ = pf.estimate()
    return math.hypot(ex - x, ey - y)


class PF(unittest.TestCase):
    def test_converges_global_init(self):
        errs = [run_pf(1000, s) for s in range(5)]
        self.assertLess(sorted(errs)[2], 0.4)           # trung vị < 0.4 m (khởi tạo toàn cục)

    def test_more_particles_not_worse(self):
        few = sum(run_pf(30, s) for s in range(8)) / 8
        many = sum(run_pf(1000, s) for s in range(8)) / 8
        self.assertLess(many, few + 0.05)

    def test_weights_normalized_and_neff(self):
        rng = random.Random(0)
        pf = b.ParticleFilter([(1.0, 1.0)], 100, rng, sigma_r=0.3, noise_v=0.05, noise_w=0.03,
                              init_box=(-2, 2, -2, 2))
        pf.update([1.0])
        self.assertAlmostEqual(sum(pf.w), 1.0, 9)
        self.assertGreaterEqual(pf.neff(), 1.0)
        self.assertLessEqual(pf.neff(), 100.0 + 1e-9)


if __name__ == "__main__":
    unittest.main()

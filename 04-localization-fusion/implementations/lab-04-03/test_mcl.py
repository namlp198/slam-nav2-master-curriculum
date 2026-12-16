"""Đặc tả nghiệm thu LAB-04-03. Bạn viết mcl.py (dùng sim_world.py). Chạy: python3 test_mcl.py -v"""
import math
import random
import unittest

import mcl
import sim_world as sw


class Components(unittest.TestCase):
    def test_wrap(self):
        self.assertAlmostEqual(mcl.wrap(2 * math.pi + 0.1), 0.1)

    def test_expected_scan_known_distances(self):
        s = mcl.expected_scan((2.0, 2.0, 0.0))
        self.assertAlmostEqual(s[0], 2.0)                          # tia 0° gặp vách x = 4 (y = 2 ∈ [0, 3])
        self.assertAlmostEqual(s[4], 6.0)                          # tia 90° gặp tường y = 8
        self.assertAlmostEqual(s[8], 2.0)                          # tia 180° gặp tường x = 0
        self.assertAlmostEqual(s[12], 2.0)                         # tia 270° gặp tường y = 0

    def test_expected_scan_rotates_with_yaw(self):
        a = mcl.expected_scan((2.0, 2.0, 0.0))
        b = mcl.expected_scan((2.0, 2.0, math.pi / 2))
        self.assertAlmostEqual(b[0], a[4])

    def test_likelihood_peaks_at_truth(self):
        pose = (3.0, 5.0, 0.4)
        z = sw.scan_at(pose)
        good = mcl.scan_likelihood(z, mcl.expected_scan(pose))
        off = mcl.scan_likelihood(z, mcl.expected_scan((3.5, 5.0, 0.4)))
        yaw = mcl.scan_likelihood(z, mcl.expected_scan((3.0, 5.0, 0.8)))
        self.assertGreater(good, off)
        self.assertGreater(good, yaw)

    def test_likelihood_robust_to_one_outlier_beam(self):
        pose = (3.0, 5.0, 0.4)
        z = sw.scan_at(pose)
        z[3] = 0.2
        ll = mcl.scan_likelihood(z, mcl.expected_scan(pose))
        self.assertGreater(ll, mcl.scan_likelihood(z, mcl.expected_scan((3.8, 5.0, 0.4))))
        self.assertTrue(math.isfinite(ll))

    def test_systematic_resample_proportions(self):
        idx = mcl.systematic_resample([0.7, 0.2, 0.1, 0.0], random.Random(1))
        self.assertEqual(len(idx), 4)
        self.assertNotIn(3, idx)
        counts = [idx.count(i) for i in range(3)]
        self.assertGreaterEqual(counts[0], 2)
        big = mcl.systematic_resample([0.7, 0.2, 0.1] + [0.0] * 7, random.Random(2))
        self.assertAlmostEqual(big.count(0) / len(big), 0.7, delta=0.11)

    def test_n_eff(self):
        self.assertAlmostEqual(mcl.n_eff([0.25] * 4), 4.0)
        self.assertAlmostEqual(mcl.n_eff([1.0, 0.0, 0.0, 0.0]), 1.0)


class Filter(unittest.TestCase):
    def test_predict_exact_without_noise(self):
        m = mcl.MCL(5, random.Random(0))
        m.p = [(1.0, 1.0, 0.0)] * 5
        m.predict(math.pi / 2, 2.0, 0.0, a=(0, 0, 0, 0))
        for q in m.p:
            self.assertAlmostEqual(q[0], 1.0, places=9)
            self.assertAlmostEqual(q[1], 3.0, places=9)
            self.assertAlmostEqual(q[2], math.pi / 2, places=9)

    def test_predict_noise_spreads_particles(self):
        m = mcl.MCL(200, random.Random(0))
        m.p = [(1.0, 1.0, 0.0)] * 200
        m.predict(0.0, 2.0, 0.0, a=(0.05, 0.05, 0.05, 0.05))
        xs = [q[0] for q in m.p]
        self.assertGreater(max(xs) - min(xs), 0.1)

    def test_estimate_circular_mean(self):
        m = mcl.MCL(2)
        m.p = [(0, 0, math.pi - 0.1), (0, 0, -math.pi + 0.1)]
        m.w = [0.5, 0.5]
        self.assertAlmostEqual(abs(m.estimate()[2]), math.pi, places=6)

    def test_spread_and_converged(self):
        m = mcl.MCL(3)
        m.p = [(1, 1, 0.5)] * 3
        m.w = [1 / 3] * 3
        self.assertAlmostEqual(m.spread()[0], 0.0, places=9)
        self.assertTrue(m.converged())
        m.p = [(0, 0, 0), (5, 5, 0), (0, 5, 0)]
        self.assertFalse(m.converged())

    def test_weight_normalizes_and_resample_resets(self):
        m = mcl.MCL(20, random.Random(3))
        m.init_gaussian((3.0, 5.0, 0.4), 0.5, 0.2)
        m.weight(sw.scan_at((3.0, 5.0, 0.4)))
        self.assertAlmostEqual(sum(m.w), 1.0, places=9)
        self.assertTrue(m.resample(thresh=1.1))
        self.assertAlmostEqual(m.w[0], 1 / 20)

    def run_track(self, m, pts, moves, steps, seed):
        srng = random.Random(seed + 100)
        for k in range(steps):
            r1, t, r2 = moves[k]
            m.predict(r1, t, r2)
            m.weight(sw.scan_at(pts[k + 1], sigma=0.05, rng=srng))
            m.resample()
        return m.estimate(), pts[steps]

    def test_converges_from_wrong_initial_pose(self):
        pts, moves = sw.trajectory(40)
        for seed in (1, 2):
            m = mcl.MCL(300, random.Random(seed))
            m.init_gaussian((pts[0][0] + 0.5, pts[0][1] - 0.4, pts[0][2] + 0.3), 0.25, 0.1)
            e, t = self.run_track(m, pts, moves, 39, seed)
            self.assertLess(math.hypot(e[0] - t[0], e[1] - t[1]), 0.45, msg=seed)
            self.assertLess(abs(mcl.wrap(e[2] - t[2])), 0.12, msg=seed)

    def test_global_localization_reduces_spread(self):
        pts, moves = sw.trajectory(40)
        m = mcl.MCL(400, random.Random(1))
        m.init_uniform(0.5, 11.5, 0.5, 7.5)
        s0 = m.spread()[0]
        self.run_track(m, pts, moves, 25, 1)
        self.assertLess(m.spread()[0], 0.2 * s0)


if __name__ == "__main__":
    unittest.main()

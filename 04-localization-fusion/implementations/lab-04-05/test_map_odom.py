"""Đặc tả nghiệm thu LAB-04-05. Bạn viết map_odom.py. Chạy: python3 test_map_odom.py -v"""
import math
import random
import unittest

import map_odom as mo

TRUE = (0.6, 12.0, -7.0)


def to_map(p, T=TRUE):
    c, s = math.cos(T[0]), math.sin(T[0])
    return (c * p[0] - s * p[1] + T[1], s * p[0] + c * p[1] + T[2])


def path(n=40):
    return [(0.5 * k, 3.0 * math.sin(0.15 * k)) for k in range(n)]


class Fit(unittest.TestCase):
    def test_exact(self):
        src = path()
        yaw, tx, ty = mo.fit_rigid_2d(src, [to_map(p) for p in src])
        self.assertAlmostEqual(yaw, TRUE[0], places=9)
        self.assertAlmostEqual(tx, TRUE[1], places=9)
        self.assertAlmostEqual(ty, TRUE[2], places=9)

    def test_noise(self):
        rng = random.Random(2)
        src = path()
        dst = [(a + rng.gauss(0, 0.05), b + rng.gauss(0, 0.05)) for a, b in map(to_map, src)]
        yaw, tx, ty = mo.fit_rigid_2d(src, dst)
        self.assertAlmostEqual(yaw, TRUE[0], delta=0.01)
        self.assertAlmostEqual(tx, TRUE[1], delta=0.1)

    def test_short_baseline_is_rejected(self):
        f = mo.MapOdomFilter(min_baseline=2.0)
        for p in [(0, 0), (0.3, 0.0), (0.6, 0.1)]:
            f.add_pair(p, to_map(p))
        self.assertIsNone(f.target())

    def test_apply_and_baseline_and_jump(self):
        x, y, yaw = mo.apply_transform((math.pi / 2, 1.0, 2.0), (1.0, 0.0, 0.0))
        self.assertAlmostEqual((x, y, yaw), (1.0, 3.0, math.pi / 2))
        self.assertAlmostEqual(mo.baseline([(0, 0), (3, 4), (1, 1)]), 5.0)
        d, a = mo.transform_jump((0.0, 0, 0), (0.1, 3, 4))
        self.assertAlmostEqual(d, 5.0)
        self.assertAlmostEqual(a, 0.1)


def feed(f, n, policy_speed=1.0, shift=None, t0=0.0, dt=1.0):
    """Đưa n cặp; `shift` cộng vào GNSS (mô phỏng GNSS nhảy). Trả danh sách T theo thời gian."""
    hist = []
    for k, p in enumerate(path(n)):
        g = to_map(p)
        if shift:
            g = (g[0] + shift[0], g[1] + shift[1])
        f.add_pair(p, g)
        hist.append(f.step(t0 + k * dt, policy_speed))
    return hist


class Policies(unittest.TestCase):
    def test_immediate(self):
        f = mo.MapOdomFilter(policy="immediate", window=10)
        h = feed(f, 20)
        self.assertAlmostEqual(h[-1][1], TRUE[1], places=6)

    def test_immediate_jumps_when_gnss_shifts(self):
        f = mo.MapOdomFilter(policy="immediate", window=8)
        feed(f, 20)
        T0 = f.T
        feed(f, 20, shift=(3.0, 0.0), t0=20.0)
        self.assertGreater(mo.transform_jump(f.T, T0)[0], 2.0)

    def test_smooth_limits_rate(self):
        f = mo.MapOdomFilter(policy="smooth", window=8, max_lin_rate=0.2, max_ang_rate=0.05)
        feed(f, 20)
        prev = f.T
        worst = 0.0
        for k in range(30):
            feed(f, 20, shift=(3.0, 0.0), t0=100.0 + 40 * k) if False else None
        t = 20.0
        for k, p in enumerate(path(60)):
            f.add_pair(p, (to_map(p)[0] + 3.0, to_map(p)[1]))
            T = f.step(t, 1.0)
            worst = max(worst, mo.transform_jump(T, prev)[0])
            prev = T
            t += 1.0
        self.assertLessEqual(worst, 0.2 + 1e-9)                      # mỗi giây không đổi quá 0.2 m
        self.assertGreater(mo.transform_jump(f.T, (TRUE[0], TRUE[1], TRUE[2]))[0], 0.5)    # đã dịch dần về hướng mới

    def test_smooth_converges_eventually(self):
        f = mo.MapOdomFilter(policy="smooth", window=8, max_lin_rate=0.5, max_ang_rate=0.5)
        feed(f, 20)
        t = 100.0
        for k in range(200):
            p = path(60)[k % 60]
            f.add_pair(p, (to_map(p)[0] + 3.0, to_map(p)[1]))
            f.step(t, 1.0)
            t += 1.0
        tg = f.target()
        self.assertLess(mo.transform_jump(f.T, tg)[0], 0.05)

    def test_when_stationary_waits(self):
        f = mo.MapOdomFilter(policy="when_stationary", window=8)
        feed(f, 20, policy_speed=0.0)
        T0 = f.T
        t = 100.0
        for p in path(20):
            f.add_pair(p, (to_map(p)[0] + 3.0, to_map(p)[1]))
            f.step(t, 1.0)
            t += 1.0
        self.assertEqual(f.T, T0)                                     # đang chạy: không đổi
        f.step(t, 0.0)
        self.assertGreater(mo.transform_jump(f.T, T0)[0], 2.0)        # đứng yên: áp dụng

    def test_map_pose_matches_apply(self):
        f = mo.MapOdomFilter(window=10)
        feed(f, 20)
        p = f.map_pose((5.0, 1.0, 0.2))
        q = mo.apply_transform(f.T, (5.0, 1.0, 0.2))
        self.assertEqual(p, q)


if __name__ == "__main__":
    unittest.main()

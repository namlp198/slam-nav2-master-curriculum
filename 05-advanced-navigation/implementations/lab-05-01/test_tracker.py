"""Đặc tả nghiệm thu LAB-05-01. Bạn viết tracker.py. Chạy: python3 test_tracker.py -v"""
import math
import unittest

import tracker as tk
from sim_dyn import simulate_approach


class TestCluster(unittest.TestCase):
    def test_two_groups(self):
        pts = [(0, 0), (0.1, 0), (0, 0.1), (5, 5), (5.1, 5), (5, 5.1), (5.1, 5.1)]
        c = tk.cluster(pts, eps=0.3)
        self.assertEqual(len(c), 2)
        sizes = sorted(n for _, n in c)
        self.assertEqual(sizes, [3, 4])

    def test_centroid(self):
        c = tk.cluster([(1, 1), (1.2, 1), (1.1, 1.2)], eps=0.5)
        (x, y), n = c[0]
        self.assertAlmostEqual(x, 1.1, places=6)
        self.assertAlmostEqual(y, 1 + 0.2 / 3, places=6)

    def test_chain_is_single_cluster(self):
        pts = [(0.25 * i, 0) for i in range(10)]
        self.assertEqual(len(tk.cluster(pts, eps=0.3)), 1)

    def test_min_size_filters_noise(self):
        pts = [(0, 0), (0.1, 0), (9, 9)]
        c = tk.cluster(pts, eps=0.3, min_size=2)
        self.assertEqual(len(c), 1)


class TestTracker(unittest.TestCase):
    def run_track(self, steps=40, dt=0.1, v=(0.8, 0.0)):
        t = tk.Tracker(gate=1.0, alpha=0.5, beta=0.3, max_missed=3)
        for k in range(steps):
            det = [(2 + v[0] * k * dt, 1 + v[1] * k * dt)]
            t.step(det, dt)
        return t

    def test_velocity_converges(self):
        t = self.run_track()
        self.assertEqual(len(t.tracks), 1)
        tr = t.tracks[0]
        self.assertAlmostEqual(tr.vx, 0.8, delta=0.08)
        self.assertAlmostEqual(tr.vy, 0.0, delta=0.08)

    def test_ids_persist_for_two_targets(self):
        t = tk.Tracker(gate=0.8, alpha=0.5, beta=0.3, max_missed=3)
        ids = None
        for k in range(30):
            dets = [(0 + 0.5 * k * 0.1, 0), (0, 4 - 0.5 * k * 0.1)]
            t.step(dets, 0.1)
            if k == 2:
                ids = sorted(tr.id for tr in t.tracks)
        self.assertEqual(sorted(tr.id for tr in t.tracks), ids)
        self.assertEqual(len(ids), 2)

    def test_track_deleted_after_misses(self):
        t = self.run_track(steps=10)
        for _ in range(5):
            t.step([], 0.1)
        self.assertEqual(len(t.tracks), 0)

    def test_survives_short_occlusion(self):
        t = self.run_track(steps=20)
        tid = t.tracks[0].id
        t.step([], 0.1)
        t.step([], 0.1)
        self.assertEqual(len(t.tracks), 1)
        self.assertEqual(t.tracks[0].id, tid)

    def test_far_detection_spawns_new_track(self):
        t = self.run_track(steps=10)
        t.step([(2 + 0.8, 1), (30.0, 30.0)], 0.1)
        self.assertEqual(len(t.tracks), 2)

    def test_predict(self):
        t = self.run_track()
        tr = t.tracks[0]
        px, py = tr.predict_at(2.0)
        self.assertAlmostEqual(px - tr.x, 2 * tr.vx, places=6)


class TestTTC(unittest.TestCase):
    def test_head_on(self):
        self.assertAlmostEqual(tk.ttc((10, 0), (-1, 0), 1.0), 9.0, places=6)

    def test_diverging(self):
        self.assertEqual(tk.ttc((10, 0), (1, 0), 1.0), math.inf)

    def test_already_inside(self):
        self.assertEqual(tk.ttc((0.5, 0), (-1, 0), 1.0), 0.0)

    def test_miss_and_graze(self):
        self.assertEqual(tk.ttc((10, 2), (-1, 0), 1.0), math.inf)
        self.assertAlmostEqual(tk.ttc((10, 2), (-1, 0), 2.5), 10 - math.sqrt(6.25 - 4), places=6)

    def test_static_relative(self):
        self.assertEqual(tk.ttc((5, 0), (0, 0), 1.0), math.inf)


class TestStopping(unittest.TestCase):
    def test_stopping_distance(self):
        self.assertAlmostEqual(tk.stopping_distance(1.5, 0.2, 1.0), 0.3 + 1.125, places=9)
        self.assertEqual(tk.stopping_distance(0.0, 0.2, 1.0), 0.0)

    def test_speed_limit_inverts(self):
        for d in (0.5, 1.0, 3.0, 8.0):
            v = tk.speed_limit(d, 0.2, 1.0)
            self.assertAlmostEqual(tk.stopping_distance(v, 0.2, 1.0), d, places=6)

    def test_margin_and_zero(self):
        self.assertEqual(tk.speed_limit(0.3, 0.2, 1.0, margin=0.3), 0.0)
        self.assertLess(tk.speed_limit(3.0, 0.2, 1.0, margin=0.5), tk.speed_limit(3.0, 0.2, 1.0))

    def test_limit_monotone_in_latency(self):
        self.assertGreater(tk.speed_limit(3.0, 0.1, 1.0), tk.speed_limit(3.0, 0.5, 1.0))


class TestScenario(unittest.TestCase):
    def test_policy_prevents_collision(self):
        r = simulate_approach(lambda g, L, a: tk.speed_limit(g, L, a, margin=0.3))
        self.assertFalse(r["collided"])
        self.assertGreater(r["min_gap"], 0.1)

    def test_no_policy_collides(self):
        r = simulate_approach(lambda g, L, a: 99.0)
        self.assertTrue(r["collided"])

    def test_short_detection_range_collides_even_with_policy(self):
        r = simulate_approach(lambda g, L, a: tk.speed_limit(g, L, a, margin=0.3), detect_range=1.0)
        self.assertTrue(r["collided"])

    def test_moving_away_obstacle_ok(self):
        r = simulate_approach(lambda g, L, a: tk.speed_limit(g, L, a, margin=0.3), obstacle_v=0.5)
        self.assertFalse(r["collided"])


if __name__ == "__main__":
    unittest.main()

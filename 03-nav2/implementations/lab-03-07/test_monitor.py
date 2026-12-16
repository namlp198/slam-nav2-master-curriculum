"""Đặc tả nghiệm thu LAB-03-07. Bạn viết monitor.py trong cùng thư mục (dùng sim_brake.py có sẵn).
Chạy: python3 test_monitor.py -v"""
import math
import unittest

import monitor as m
import sim_brake as sb

SQUARE = [(1.0, 1.0), (1.0, -1.0), (-1.0, -1.0), (-1.0, 1.0)]
FOOT = [(0.35, 0.3), (0.35, -0.3), (-0.3, -0.3), (-0.3, 0.3)]


class Formulas(unittest.TestCase):
    def test_stop_distance_table(self):
        # bài 3.8 mục 4.2
        for v, tau, d, want in ((0.5, 0.15, 0.5, 0.325), (1.0, 0.15, 1.0, 0.65), (1.5, 0.20, 1.0, 1.425),
                                (2.0, 0.20, 1.5, 1.733)):
            self.assertAlmostEqual(m.stop_distance(v, tau, d), want, places=3)

    def test_stop_distance_quadratic(self):
        a, b = m.stop_distance(1.0, 0.0, 1.0), m.stop_distance(2.0, 0.0, 1.0)
        self.assertAlmostEqual(b / a, 4.0)
        self.assertEqual(m.stop_distance(-1.0, 0.2, 1.0), m.stop_distance(1.0, 0.2, 1.0))

    def test_latency_budget(self):
        comp = {"lidar": 0.100, "proc": 0.010, "monitor": 0.020, "dds": 0.005, "adapter": 0.020, "actuator": 0.080}
        self.assertAlmostEqual(m.latency_budget(comp), 0.235)
        self.assertAlmostEqual(m.latency_budget(list(comp.values())), 0.235)
        self.assertAlmostEqual(m.stop_distance(1.0, m.latency_budget(comp), 1.0), 0.735)

    def test_point_in_polygon(self):
        self.assertTrue(m.point_in_polygon((0, 0), SQUARE))
        self.assertFalse(m.point_in_polygon((1.5, 0), SQUARE))
        self.assertFalse(m.point_in_polygon((0, -1.01), SQUARE))

    def test_scan_to_points(self):
        pts = m.scan_to_points([1.0, float("inf"), 2.0, float("nan"), 0.01, 100.0], 0.0, math.pi / 2, 0.05, 30.0)
        self.assertEqual(len(pts), 2)
        self.assertAlmostEqual(pts[0][0], 1.0)
        self.assertAlmostEqual(pts[1][0], 2.0 * math.cos(math.pi), places=9)

    def test_design_zones(self):
        z = m.design_zones(1.0, 0.2, 1.0, front=0.35, rear=0.3, half_width=0.3, margin=0.1)
        self.assertAlmostEqual(z["s_stop"], 0.7)
        xs = [p[0] for p in z["stop"]]
        self.assertAlmostEqual(max(xs), 0.35 + 0.7 + 0.1)
        self.assertAlmostEqual(min(xs), -0.4)
        self.assertGreater(max(p[0] for p in z["slow"]), max(xs))


def single(action, **kw):
    return m.CollisionMonitor([m.Polygon("z", SQUARE, action, **kw)])


class Actions(unittest.TestCase):
    def src(self, pts, stamp=0.0):
        return {"scan": (stamp, pts)}

    def test_no_obstacle_passes(self):
        out, info = single("stop").process((0.5, 0.0, 0.2), self.src([(5, 5)]), 0.1)
        self.assertEqual(out, (0.5, 0.0, 0.2))
        self.assertEqual(info["active"], [])

    def test_stop(self):
        out, info = single("stop").process((0.5, 0.0, 0.2), self.src([(0.5, 0.0)]), 0.1)
        self.assertEqual(out, (0.0, 0.0, 0.0))
        self.assertEqual(info["active"], ["z"])

    def test_min_points(self):
        mon = single("stop", min_points=3)
        self.assertEqual(mon.process((0.5, 0, 0), self.src([(0.5, 0.0), (0.4, 0.0)]), 0)[0], (0.5, 0, 0))
        self.assertEqual(mon.process((0.5, 0, 0), self.src([(0.5, 0.0), (0.4, 0.0), (0.3, 0.1)]), 0)[0], (0, 0, 0))

    def test_slowdown(self):
        out, _ = single("slowdown", slowdown_ratio=0.4).process((1.0, 0.0, 0.5), self.src([(0.5, 0)]), 0)
        self.assertAlmostEqual(out[0], 0.4)
        self.assertAlmostEqual(out[2], 0.2)

    def test_limit(self):
        out, _ = single("limit", linear_limit=0.3, angular_limit=0.4).process((1.0, 0.0, 1.0), self.src([(0.5, 0)]), 0)
        self.assertEqual(out, (0.3, 0.0, 0.4))
        out, _ = single("limit", linear_limit=0.3, angular_limit=0.4).process((0.2, 0.0, -1.0), self.src([(0.5, 0)]), 0)
        self.assertEqual(out, (0.2, 0.0, -0.4))

    def test_stop_wins_over_slowdown(self):
        mon = m.CollisionMonitor([m.Polygon("slow", SQUARE, "slowdown", slowdown_ratio=0.5),
                                  m.Polygon("stop", [(0.2, 0.2), (0.2, -0.2), (-0.2, -0.2), (-0.2, 0.2)], "stop")])
        out, info = mon.process((1.0, 0, 0), self.src([(0.1, 0.0)]), 0)
        self.assertEqual(out, (0, 0, 0))
        self.assertIn("stop", info["active"])
        out, info = mon.process((1.0, 0, 0), self.src([(0.6, 0.0)]), 0)
        self.assertAlmostEqual(out[0], 0.5)

    def test_stale_source_stops(self):
        mon = m.CollisionMonitor([m.Polygon("z", SQUARE, "slowdown")], source_timeout=0.5)
        out, info = mon.process((1.0, 0, 0), {"scan": (0.0, [])}, 1.0)
        self.assertEqual(out, (0, 0, 0))
        self.assertEqual(info["stale"], ["scan"])
        out, info = mon.process((1.0, 0, 0), {"scan": (0.8, [])}, 1.0)
        self.assertEqual(out, (1.0, 0, 0))

    def test_multiple_sources_merge(self):
        mon = single("stop")
        out, _ = mon.process((1.0, 0, 0), {"scan": (0, [(5, 5)]), "range": (0, [(0.3, 0.0)])}, 0)
        self.assertEqual(out, (0, 0, 0))


class Approach(unittest.TestCase):
    def mon(self, T=2.0):
        return m.CollisionMonitor([m.Polygon("fp", FOOT, "approach", time_before_collision=T, simulation_time_step=0.02)])

    def test_far_obstacle_unrestricted(self):
        out, _ = self.mon().process((0.5, 0, 0), {"scan": (0, [(8.0, 0.0)])}, 0)
        self.assertEqual(out, (0.5, 0, 0))

    def test_speed_limited_by_time_to_collision(self):
        # mép trước footprint ở x=0.35; tường ở x=1.35 → khoảng trống 1.0 m; T=2 s → v ≤ 0.5 m/s (bài 3.8)
        out, info = self.mon().process((1.0, 0, 0), {"scan": (0, [(1.35, 0.0)])}, 0)
        self.assertEqual(info["active"], ["fp"])
        self.assertAlmostEqual(out[0], 0.5, delta=0.03)

    def test_slower_cmd_not_restricted(self):
        out, _ = self.mon().process((0.4, 0, 0), {"scan": (0, [(1.35, 0.0)])}, 0)
        self.assertAlmostEqual(out[0], 0.4)

    def test_stops_when_already_touching(self):
        out, _ = self.mon().process((1.0, 0, 0), {"scan": (0, [(0.2, 0.0)])}, 0)
        self.assertEqual(out[0], 0.0)

    def test_collision_time_function(self):
        tc = m.collision_time(FOOT, (1.0, 0.0, 0.0), [(1.35, 0.0)], 5.0, 0.01)
        self.assertAlmostEqual(tc, 1.0, delta=0.02)
        self.assertIsNone(m.collision_time(FOOT, (1.0, 0.0, 0.0), [(10.0, 0.0)], 2.0, 0.05))
        self.assertIsNone(m.collision_time(FOOT, (-1.0, 0.0, 0.0), [(1.35, 0.0)], 5.0, 0.05))   # đi lùi

    def test_turning_sweeps_corner(self):
        # vật ở bên trái phía trước: chạy thẳng không chạm, nhưng quay trái thì góc thân quét tới
        pts = [(0.2, 0.5)]
        self.assertIsNone(m.collision_time(FOOT, (0.3, 0.0, 0.0), pts, 3.0, 0.02))
        self.assertIsNotNone(m.collision_time(FOOT, (0.3, 0.0, 1.0), pts, 3.0, 0.02))


class ClosedLoop(unittest.TestCase):
    def run_v(self, v, tau_model, decel=1.0, margin=0.1):
        z = m.design_zones(v, tau_model, decel, front=0.35, rear=0.3, half_width=0.3, margin=margin)
        mon = m.CollisionMonitor([m.Polygon("stop", z["stop"], "stop", min_points=2)])
        return sb.simulate_brake(mon, v, tau_sense=0.1, tau_act=0.1, decel=decel)

    def test_zone_from_formula_stops_in_time(self):
        for v in (0.5, 1.0, 1.5):
            r = self.run_v(v, 0.2)                         # τ_model = τ_sense + τ_act
            self.assertFalse(r["collided"], msg=f"v={v}")
            self.assertAlmostEqual(r["gap"], 0.1, delta=0.03, msg=f"v={v}")   # còn đúng phần lề

    def test_ignoring_latency_collides_at_speed(self):
        r = self.run_v(1.0, 0.0)
        self.assertTrue(r["collided"])
        self.assertLess(r["gap"], 0.0)

    def test_gap_shrinks_when_decel_overestimated(self):
        # tin d = 1.5 trong khi thật là 1.0 → đâm
        z = m.design_zones(1.5, 0.2, 1.5, front=0.35, rear=0.3, half_width=0.3, margin=0.1)
        mon = m.CollisionMonitor([m.Polygon("stop", z["stop"], "stop", min_points=2)])
        r = sb.simulate_brake(mon, 1.5, tau_sense=0.1, tau_act=0.1, decel=1.0)
        self.assertTrue(r["collided"])


if __name__ == "__main__":
    unittest.main()

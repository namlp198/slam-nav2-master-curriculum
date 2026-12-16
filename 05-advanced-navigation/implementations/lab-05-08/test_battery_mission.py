"""Đặc tả nghiệm thu LAB-05-08 ☆. Bạn viết battery_mission.py. Chạy: python3 test_battery_mission.py -v"""
import math
import unittest

import battery_mission as bm

CAP = 200.0     # Wh
P0, K = 30.0, 20.0   # W nền; hệ số ~v³


class TestEnergy(unittest.TestCase):
    def test_power_and_energy_per_m(self):
        self.assertAlmostEqual(bm.power(1.0, P0, K), 50.0, places=9)
        self.assertAlmostEqual(bm.energy_per_m(1.0, P0, K), 50.0 / 3600.0, places=9)    # Wh/m

    def test_optimal_speed(self):
        v = bm.optimal_speed(P0, K)
        self.assertAlmostEqual(v, (P0 / (2 * K)) ** (1 / 3), places=9)
        e0 = bm.energy_per_m(v, P0, K)
        self.assertLess(e0, bm.energy_per_m(v * 0.7, P0, K))
        self.assertLess(e0, bm.energy_per_m(v * 1.4, P0, K))

    def test_soc_after(self):
        s = bm.soc_after(1.0, 1000.0, 1.0, CAP, P0, K)
        self.assertAlmostEqual(s, 1.0 - 1000 * 50 / 3600 / CAP, places=9)
        self.assertEqual(bm.soc_after(0.01, 1e6, 1.0, CAP, P0, K), 0.0)


class TestDecision(unittest.TestCase):
    def kw(self, **o):
        d = dict(v=1.0, cap_wh=CAP, p0=P0, k=K, soc_min=0.15, margin=0.2)
        d.update(o)
        return d

    def test_reserve_includes_margin_and_min(self):
        r = bm.reserve_soc(500.0, **self.kw())
        need = 500 * 50 / 3600 / CAP
        self.assertAlmostEqual(r, 0.15 + need * 1.2, places=9)

    def test_continue_when_enough(self):
        self.assertEqual(bm.decide(0.9, 200.0, 100.0, **self.kw()), "continue")

    def test_return_when_cannot_finish_and_return(self):
        # SOC đủ để về home nhưng không đủ để làm nốt nhiệm vụ rồi về
        self.assertEqual(bm.decide(0.30, 2000.0, 300.0, **self.kw()), "return_to_dock")

    def test_abort_when_cannot_even_return(self):
        self.assertEqual(bm.decide(0.16, 2000.0, 3000.0, **self.kw()), "abort_low_battery")

    def test_boundary_monotone(self):
        outs = [bm.decide(s / 100.0, 1500.0, 300.0, **self.kw()) for s in range(10, 101, 5)]
        order = {"abort_low_battery": 0, "return_to_dock": 1, "continue": 2}
        vals = [order[o] for o in outs]
        self.assertEqual(vals, sorted(vals))
        self.assertIn("continue", outs)
        self.assertIn("return_to_dock", outs)

    def test_max_loops(self):
        n = bm.max_loops(0.95, 400.0, 100.0, **self.kw())
        self.assertGreaterEqual(n, 1)
        soc_after_n = bm.soc_after(0.95, n * 400.0, 1.0, CAP, P0, K)
        self.assertGreaterEqual(soc_after_n, bm.reserve_soc(100.0, **self.kw()) - 1e-9)
        soc_after_n1 = bm.soc_after(0.95, (n + 1) * 400.0, 1.0, CAP, P0, K)
        self.assertLess(soc_after_n1, bm.reserve_soc(100.0, **self.kw()))

    def test_hysteresis_charge(self):
        c = bm.ChargeController(resume_soc=0.9)
        self.assertFalse(c.done(0.5))
        self.assertFalse(c.done(0.89))
        self.assertTrue(c.done(0.9))


class TestDocking(unittest.TestCase):
    DOCK = (10.0, 5.0, math.pi / 2)    # đế quay mặt về +y; robot phải tiến vào theo −y... (hướng đế = hướng robot khi vào)

    def test_approach_pose(self):
        x, y, yaw = bm.approach_pose(self.DOCK, standoff=0.8)
        self.assertAlmostEqual(x, 10.0, places=9)
        self.assertAlmostEqual(y, 5.0 - 0.8, places=9)
        self.assertAlmostEqual(yaw, math.pi / 2, places=9)

    def test_alignment_ok(self):
        ok, lat, lon, dyaw = bm.dock_alignment((10.01, 4.2, math.pi / 2 + 0.02), self.DOCK)
        self.assertTrue(ok)
        self.assertAlmostEqual(lat, -0.01, places=9)       # sai số ngang trong khung đế (trái +)
        self.assertAlmostEqual(lon, -0.8, places=9)        # còn cách đế 0.8 m (âm = phía sau đế)
        self.assertAlmostEqual(dyaw, 0.02, places=9)

    def test_alignment_fail_lateral(self):
        ok, *_ = bm.dock_alignment((10.10, 4.2, math.pi / 2), self.DOCK, tol_lat=0.03)
        self.assertFalse(ok)

    def test_alignment_fail_yaw(self):
        ok, *_ = bm.dock_alignment((10.0, 4.2, math.pi / 2 + math.radians(8)), self.DOCK, tol_yaw=math.radians(3))
        self.assertFalse(ok)

    def test_yaw_wraps(self):
        ok, lat, lon, dyaw = bm.dock_alignment((10.0, 4.2, math.pi / 2 + 2 * math.pi + 0.01), self.DOCK)
        self.assertAlmostEqual(dyaw, 0.01, places=9)
        self.assertTrue(ok)


if __name__ == "__main__":
    unittest.main()

"""Đặc tả nghiệm thu LAB-05-06. Bạn viết outdoor_e2e.py. Chạy: python3 test_outdoor_e2e.py -v"""
import unittest

import outdoor_e2e as oe
import sim_route as sr

TAU = 0.5


class AlwaysFuse:
    """Chính sách ngây thơ: luôn dùng GNSS, luôn chạy hết tốc độ."""
    def step(self, fix, ds):
        return True, 1.0


class NeverStop:
    """Chỉ dùng GNSS khi RTK; không bao giờ dừng."""
    def step(self, fix, ds):
        return fix in ("rtk_fixed", "rtk_float"), 1.0


OUTAGE = [(0, "rtk_fixed"), (60, "none"), (200, "rtk_fixed")]
STANDALONE = [(0, "rtk_fixed"), (60, "standalone"), (120, "rtk_fixed")]


class TestBudget(unittest.TestCase):
    def test_budget(self):
        p = oe.DegradationPolicy(tau=0.5, drift_pct=1.0, sigma_fix=0.05)
        self.assertAlmostEqual(p.budget, 45.0, places=9)
        p = oe.DegradationPolicy(tau=0.5, drift_pct=0.5, sigma_fix=0.05)
        self.assertAlmostEqual(p.budget, 90.0, places=9)

    def test_zero_budget_when_tau_le_sigma(self):
        self.assertEqual(oe.DegradationPolicy(tau=0.05, drift_pct=1.0, sigma_fix=0.05).budget, 0.0)


class TestPolicy(unittest.TestCase):
    def test_good_fix_full_speed(self):
        p = oe.DegradationPolicy(0.5, 1.0, 0.2)
        self.assertEqual(p.step("rtk_fixed", 0.0), (True, 1.0))

    def test_float_reduced_speed_and_fuse(self):
        p = oe.DegradationPolicy(0.5, 1.0, 0.2)
        use, sf = p.step("rtk_float", 0.0)
        self.assertTrue(use)
        self.assertLess(sf, 1.0)

    def test_standalone_not_fused(self):
        p = oe.DegradationPolicy(0.5, 1.0, 0.2)
        self.assertFalse(p.step("standalone", 0.0)[0])
        self.assertFalse(p.step("dgps", 0.0)[0])

    def test_slow_then_stop_by_distance(self):
        p = oe.DegradationPolicy(0.5, 1.0, 0.2)          # ngân sách 30 m
        self.assertEqual(p.step("none", 5.0), (False, 1.0))
        use, sf = p.step("none", 12.0)                    # đã 17 m ≥ 50 %
        self.assertEqual((use, sf), (False, 0.5))
        self.assertEqual(p.step("none", 11.0), (False, 0.0))    # 28 m ≥ 90 % ngân sách

    def test_reset_on_recovery(self):
        p = oe.DegradationPolicy(0.5, 1.0, 0.2)
        p.step("none", 28.0)
        p.step("rtk_fixed", 0.0)
        self.assertEqual(p.step("none", 5.0), (False, 1.0))


class TestEndToEnd(unittest.TestCase):
    def test_policy_keeps_error_in_corridor_and_completes(self):
        log = sr.run(oe.DegradationPolicy(TAU, 1.0, 0.2), OUTAGE)
        r = oe.evaluate(log, TAU, route_len=300.0)
        self.assertTrue(r["completed"])
        self.assertLessEqual(r["max_e"], TAU)
        self.assertEqual(r["frac_out"], 0.0)
        self.assertGreater(r["stopped_time"], 30.0)
        self.assertLessEqual(r["max_no_gnss_dist"], 0.9 * 30.0 + 1.0)

    def test_naive_fuse_violates_with_standalone(self):
        r = oe.evaluate(sr.run(AlwaysFuse(), STANDALONE), TAU, route_len=300.0)
        self.assertGreater(r["max_e"], 2.0)
        self.assertGreater(r["frac_out"], 0.0)

    def test_never_stop_violates_with_outage(self):
        r = oe.evaluate(sr.run(NeverStop(), OUTAGE), TAU, route_len=300.0)
        self.assertGreater(r["max_e"], TAU)
        self.assertGreater(r["max_no_gnss_dist"], 100.0)

    def test_policy_with_standalone_period(self):
        r = oe.evaluate(sr.run(oe.DegradationPolicy(TAU, 1.0, 0.2), STANDALONE), TAU, route_len=300.0)
        self.assertLessEqual(r["max_e"], TAU)
        self.assertTrue(r["completed"])

    def test_permanent_loss_stops_and_does_not_complete(self):
        sched = [(0, "rtk_fixed"), (60, "none")]
        r = oe.evaluate(sr.run(oe.DegradationPolicy(TAU, 1.0, 0.2), sched, T=600.0), TAU, route_len=300.0)
        self.assertFalse(r["completed"])
        self.assertLessEqual(r["max_e"], TAU)


class TestEvaluate(unittest.TestCase):
    def test_metrics(self):
        log = [dict(t=1, s=1, e=0.1, fix="rtk_fixed", use=True, sf=1.0),
               dict(t=2, s=1, e=0.6, fix="none", use=False, sf=0.0),
               dict(t=3, s=2, e=0.2, fix="none", use=False, sf=1.0)]
        r = oe.evaluate(log, 0.5, route_len=2.0, dt=1.0)
        self.assertAlmostEqual(r["max_e"], 0.6, places=9)
        self.assertAlmostEqual(r["frac_out"], 1 / 3, places=9)
        self.assertAlmostEqual(r["stopped_time"], 1.0, places=9)
        self.assertTrue(r["completed"])
        self.assertAlmostEqual(r["max_no_gnss_dist"], 1.0, places=9)


if __name__ == "__main__":
    unittest.main()

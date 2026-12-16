"""Đặc tả nghiệm thu LAB-04-07. Bạn viết gnss_policy.py (dùng sim_outage.py). Chạy: python3 test_gnss_policy.py -v"""
import unittest

import gnss_policy as gp
import sim_outage as so


def run_policy(schedule, T=200, corr_loss_at=None, pol=None):
    pol = pol or gp.GnssPolicy()
    states = []
    for (t, ft, sg, age) in so.make_epochs(T, 1.0, schedule, corr_loss_at):
        states.append((t, pol.update(t, ft, sg, age)))
    return pol, states


class Classify(unittest.TestCase):
    def test_instant_classes(self):
        self.assertEqual(gp.classify("rtk_fixed", 0.02, 1.0), gp.G0)
        self.assertEqual(gp.classify("rtk_fixed", 0.02, 10.0), gp.G1)       # hiệu chỉnh cũ → hạ
        self.assertEqual(gp.classify("rtk_float", 0.3, 1.0), gp.G1)
        self.assertEqual(gp.classify("rtk_float", 0.8, 1.0), gp.G2)
        self.assertEqual(gp.classify("dgps", 1.0, 1.0), gp.G2)
        self.assertEqual(gp.classify("standalone", 3.0, 1.0), gp.G2)
        self.assertEqual(gp.classify("none", None, 1.0), gp.G3)


class Machine(unittest.TestCase):
    def test_degrade_immediately(self):
        pol, st = run_policy([(0, "rtk_fixed"), (50, "rtk_float"), (100, "standalone"), (150, "none")])
        d = dict(st)
        self.assertEqual(d[40.0], gp.G0)
        self.assertEqual(d[51.0], gp.G1)
        self.assertEqual(d[101.0], gp.G2)
        self.assertEqual(d[151.0], gp.G3)

    def test_recovery_needs_hold(self):
        pol, st = run_policy([(0, "none"), (20, "rtk_fixed")], T=40)
        d = dict(st)
        self.assertEqual(d[22.0], gp.G3)               # chưa giữ đủ 5 s
        self.assertEqual(d[26.0], gp.G0)

    def test_no_flapping(self):
        sched = [(t, "rtk_fixed" if (t // 2) % 2 == 0 else "rtk_float") for t in range(0, 100, 2)]
        pol, st = run_policy(sched, T=100)
        changes = [x for x in pol.log if x[0] > 10]
        self.assertLessEqual(len(changes), 2)           # không đổi qua lại theo từng nhịp

    def test_corr_age_degrades_fixed(self):
        pol, st = run_policy([(0, "rtk_fixed")], T=80, corr_loss_at=20)
        d = dict(st)
        self.assertEqual(d[10.0], gp.G0)
        self.assertEqual(d[30.0], gp.G1)               # tuổi > 5 s
        self.assertEqual(d[60.0], gp.G2)               # tuổi > 30 s

    def test_gated_out_for_long_goes_g3(self):
        pol = gp.GnssPolicy()
        for t in range(0, 5):
            pol.update(t, "rtk_fixed", 0.02, 1.0)
        s = None
        for t in range(5, 30):
            s = pol.update(t, "rtk_fixed", 0.02, 1.0, gated_out=True)
        self.assertEqual(s, gp.G3)


class Policy(unittest.TestCase):
    def test_fusion_policy(self):
        self.assertEqual(gp.fusion_policy(gp.G0), (True, 1.0, 1.0))
        self.assertEqual(gp.fusion_policy(gp.G1), (True, 4.0, 0.5))
        self.assertFalse(gp.fusion_policy(gp.G2)[0])
        self.assertEqual(gp.fusion_policy(gp.G3)[2], 0.0)


class Budget(unittest.TestCase):
    def test_drift_budget(self):
        self.assertAlmostEqual(gp.drift_budget(0.5, 0.05, 1.0), 30.0)            # γ mặc định 1.5
        self.assertAlmostEqual(gp.drift_budget(0.5, 0.05, 0.5), 60.0)
        self.assertAlmostEqual(gp.drift_budget(0.5, 0.05, 1.0, safety=1.0), 45.0)
        self.assertEqual(gp.drift_budget(0.04, 0.05, 1.0), 0.0)
        self.assertAlmostEqual(gp.time_budget(45.0, 0.9), 50.0)

    def test_monitor_stops_before_tolerance(self):
        tol, drift = 0.5, 1.0
        budget = gp.drift_budget(tol, 0.05, drift)
        mon = gp.DriftMonitor(budget, margin=0.9)
        dist, status = 0.0, "ok"
        while status == "ok":
            dist += 0.5
            status = mon.step(0.5, gnss_ok=False)
        self.assertLessEqual(so.odom_lateral_error(dist, drift) + 0.05, tol)
        self.assertGreater(dist, 0.8 * budget)

    def test_monitor_resets_on_good_gnss(self):
        mon = gp.DriftMonitor(45.0)
        for _ in range(60):
            mon.step(0.5, False)
        self.assertEqual(mon.step(0.5, True), "ok")
        self.assertEqual(mon.dist, 0.0)

    def test_outage_scenario_end_to_end(self):
        budget = gp.drift_budget(0.5, 0.05, 1.0)
        mon = gp.DriftMonitor(budget)
        pol = gp.GnssPolicy()
        v, dist_out, stopped_at = 0.9, 0.0, None
        for (t, ft, sg, age) in so.make_epochs(300, 1.0, [(0, "rtk_fixed"), (60, "none"), (200, "rtk_fixed")]):
            s = pol.update(t, ft, sg, age)
            ok = gp.fusion_policy(s)[0]
            status = mon.step(v * gp.fusion_policy(s)[2] if s != gp.G3 else v, ok)
            if status == "stop" and stopped_at is None:
                stopped_at = t
        self.assertIsNotNone(stopped_at)
        self.assertGreater(stopped_at, 60.0)
        self.assertLess(stopped_at, 200.0)


if __name__ == "__main__":
    unittest.main()

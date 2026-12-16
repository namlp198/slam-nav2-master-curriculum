"""Đặc tả nghiệm thu LAB-04-08. Bạn viết health_monitor.py. Chạy: python3 test_health_monitor.py -v"""
import unittest

import health_monitor as hm


def feed(m, n, **kw):
    r = None
    for _ in range(n):
        r = m.update(**kw)
    return r


class Levels(unittest.TestCase):
    def test_constants(self):
        self.assertEqual((hm.OK, hm.WARN, hm.ERROR, hm.STALE), (0, 1, 2, 3))      # khớp diagnostic_msgs/DiagnosticStatus

    def test_healthy(self):
        r = feed(hm.HealthMonitor(), 5, cov_trace=0.01, nis=2.0, jump=0.0, ages={"gnss": 0.1, "odom": 0.05})
        self.assertEqual(r["level"], hm.OK)
        self.assertEqual(r["message"], "OK")
        self.assertEqual(hm.summary(r["level"]), "HEALTHY")

    def test_covariance_levels_with_debounce(self):
        m = hm.HealthMonitor()
        r = m.update(cov_trace=0.5)
        self.assertEqual(r["checks"]["covariance"], hm.OK)           # lần 1: chưa đủ debounce
        r = feed(m, 3, cov_trace=0.5)
        self.assertEqual(r["checks"]["covariance"], hm.WARN)
        r = feed(m, 3, cov_trace=2.0)
        self.assertEqual(r["checks"]["covariance"], hm.ERROR)
        self.assertEqual(hm.summary(r["level"]), "LOST")

    def test_recovers_immediately(self):
        m = hm.HealthMonitor()
        feed(m, 5, cov_trace=2.0)
        r = m.update(cov_trace=0.01)
        self.assertEqual(r["checks"]["covariance"], hm.OK)

    def test_nis_consistency(self):
        m = hm.HealthMonitor(dict(nis_window=10))
        feed(m, 10, cov_trace=0.01, nis=2.0)                                       # NIS/dof = 1: nhất quán
        self.assertEqual(m.update(cov_trace=0.01, nis=2.0)["checks"]["consistency"], hm.OK)
        m2 = hm.HealthMonitor(dict(nis_window=10))
        r = feed(m2, 15, cov_trace=0.01, nis=12.0)                                 # NIS/dof = 6 > 4
        self.assertEqual(r["checks"]["consistency"], hm.ERROR)
        m3 = hm.HealthMonitor(dict(nis_window=10))
        r = feed(m3, 15, cov_trace=0.01, nis=6.0)                                  # NIS/dof = 3
        self.assertEqual(r["checks"]["consistency"], hm.WARN)

    def test_jump_is_error(self):
        m = hm.HealthMonitor()
        r = feed(m, 3, cov_trace=0.01, jump=0.8)
        self.assertEqual(r["checks"]["jump"], hm.ERROR)
        self.assertEqual(r["level"], hm.ERROR)
        self.assertIn("jump", r["message"])

    def test_stale_source(self):
        m = hm.HealthMonitor()
        r = feed(m, 3, cov_trace=0.01, ages={"gnss": 0.1, "lidar": 3.0})
        self.assertEqual(r["checks"]["data_age"], hm.STALE)
        self.assertEqual(r["level"], hm.STALE)

    def test_worst_of_and_message(self):
        m = hm.HealthMonitor()
        r = feed(m, 3, cov_trace=0.5, jump=0.8)
        self.assertEqual(r["level"], hm.ERROR)
        self.assertIn("jump", r["message"])
        self.assertNotIn("covariance", r["message"])


if __name__ == "__main__":
    unittest.main()

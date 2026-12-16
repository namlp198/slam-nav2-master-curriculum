"""Đặc tả nghiệm thu LAB-04-06. Bạn viết tf_audit.py. Chạy: python3 test_tf_audit.py -v"""
import math
import unittest

import tf_audit as ta


def rec(t, parent, child, x=0.0, y=0.0, yaw=0.0, pub="x"):
    return dict(t=t, parent=parent, child=child, x=x, y=y, yaw=yaw, pub=pub)


def good_log():
    out = []
    for k in range(200):
        t = k * 0.02
        out.append(rec(t, "odom", "base_link", x=0.5 * t, pub="ekf_local"))
        if k % 10 == 0:
            out.append(rec(t, "map", "odom", x=10.0, y=5.0, pub="amcl"))
    return out


OWN = {("odom", "base_link"): "ekf_local", ("map", "odom"): "amcl"}


class Audit(unittest.TestCase):
    def test_edges_and_ownership(self):
        log = good_log()
        self.assertEqual(ta.edges(log), [("map", "odom"), ("odom", "base_link")])
        self.assertEqual(ta.ownership(log)[("map", "odom")], {"amcl"})

    def test_rate(self):
        log = good_log()
        self.assertAlmostEqual(ta.rate_hz(log, ("odom", "base_link")), 50.0, delta=0.5)
        self.assertAlmostEqual(ta.rate_hz(log, ("map", "odom")), 5.0, delta=0.2)
        self.assertEqual(ta.rate_hz(log, ("a", "b")), 0.0)

    def test_clean_log_passes(self):
        rep = ta.audit(good_log(), OWN)
        self.assertEqual(rep["multi_publisher"], [])
        self.assertEqual(rep["multi_parent"], [])
        self.assertFalse(rep["cycle"])
        self.assertEqual(rep["wrong_owner"], [])
        self.assertEqual(rep["odom_jumps"], [])

    def test_two_publishers_on_odom_edge(self):
        log = good_log() + [rec(0.5, "odom", "base_link", x=0.25, pub="wheel_driver")]
        rep = ta.audit(log, OWN)
        self.assertEqual(rep["multi_publisher"], [("odom", "base_link")])
        self.assertEqual(rep["wrong_owner"], [("odom", "base_link")])

    def test_wrong_owner_single_publisher(self):
        log = [r if r["child"] != "odom" else dict(r, pub="gnss_node") for r in good_log()]
        self.assertEqual(ta.audit(log, OWN)["wrong_owner"], [("map", "odom")])

    def test_multi_parent(self):
        log = good_log() + [rec(0.1, "map", "base_link", pub="slam")]
        self.assertEqual(ta.multi_parent(log), ["base_link"])

    def test_cycle(self):
        log = [rec(0, "a", "b"), rec(0, "b", "c"), rec(0, "c", "a")]
        self.assertTrue(ta.has_cycle(log))
        self.assertFalse(ta.has_cycle(good_log()))

    def test_jump_detection_on_odom(self):
        log = [r if not (r["child"] == "base_link" and r["t"] > 2.0) else dict(r, x=r["x"] + 0.4) for r in good_log()]
        j = ta.jumps(log, ("odom", "base_link"), max_lin=0.1, max_ang=0.1)
        self.assertEqual(len(j), 1)
        self.assertAlmostEqual(j[0][1], 0.4, delta=0.02)       # 0.4 nhảy + 0.01 chuyển động thường
        self.assertEqual(len(ta.audit(log, OWN)["odom_jumps"]), 1)

    def test_yaw_wrap_not_a_jump(self):
        log = [rec(0.0, "odom", "base_link", yaw=math.pi - 0.01), rec(0.1, "odom", "base_link", yaw=-math.pi + 0.01)]
        self.assertEqual(ta.jumps(log, ("odom", "base_link"), 1.0, 0.1), [])

    def test_map_odom_jump_allowed_larger(self):
        log = [r if not (r["child"] == "odom" and r["t"] > 2.0) else dict(r, x=r["x"] + 0.3) for r in good_log()]
        rep = ta.audit(log, OWN)
        self.assertEqual(rep["map_odom_jumps"], [])                  # 0.3 m < 0.5 m cho phép của map→odom
        self.assertEqual(rep["odom_jumps"], [])

    def test_stale(self):
        log = [r for r in good_log() if not (r["child"] == "base_link" and r["t"] > 2.0)]
        self.assertEqual(ta.stale_edges(log, now=3.98, timeout=1.0), [("odom", "base_link")])
        self.assertEqual(ta.audit(log, OWN, now=3.98, timeout=1.0)["stale"], [("odom", "base_link")])


if __name__ == "__main__":
    unittest.main()

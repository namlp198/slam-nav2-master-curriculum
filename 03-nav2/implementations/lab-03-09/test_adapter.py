"""Đặc tả nghiệm thu LAB-03-09. Bạn viết adapter.py trong cùng thư mục. Chạy: python3 test_adapter.py -v"""
import math
import unittest

import adapter as ad

L, DMAX = 0.5, math.radians(30)


class Ackermann(unittest.TestCase):
    def test_straight(self):
        v, d, f = ad.ackermann(0.5, 0.0, L, DMAX)
        self.assertEqual((v, d, f), (0.5, 0.0, "ok"))

    def test_nominal_turn(self):
        v, d, f = ad.ackermann(0.5, 0.3, L, DMAX)
        self.assertAlmostEqual(d, math.atan(L * 0.3 / 0.5))
        self.assertEqual(f, "ok")

    def test_saturation_lesson(self):
        v, d, f = ad.ackermann(0.3, 0.6, L, DMAX)      # cần 45° > 30°
        self.assertEqual(f, "saturated")
        self.assertAlmostEqual(d, DMAX)
        self.assertAlmostEqual(math.degrees(math.atan(L * 0.6 / 0.3)), 45.0)

    def test_no_turn_at_rest(self):
        v, d, f = ad.ackermann(0.02, 0.3, L, DMAX)
        self.assertEqual((d, f), (0.0, "no_turn_at_rest"))
        self.assertEqual(ad.ackermann(0.0, 0.0, L, DMAX)[2], "ok")

    def test_reverse_sign(self):
        _, d_f, _ = ad.ackermann(0.5, 0.3, L, DMAX)
        _, d_r, _ = ad.ackermann(-0.5, 0.3, L, DMAX)
        self.assertAlmostEqual(d_r, -d_f)               # lùi: dấu góc lái đổi cho cùng ω

    def test_negative_saturation(self):
        _, d, f = ad.ackermann(0.3, -0.6, L, DMAX)
        self.assertAlmostEqual(d, -DMAX)
        self.assertEqual(f, "saturated")

    def test_omega_max_formula(self):
        v = 0.3
        w_max = v * math.tan(DMAX) / L
        self.assertAlmostEqual(w_max, 0.346, places=3)
        self.assertEqual(ad.ackermann(v, w_max * 0.99, L, DMAX)[2], "ok")
        self.assertEqual(ad.ackermann(v, w_max * 1.01, L, DMAX)[2], "saturated")


class DiffDrive(unittest.TestCase):
    def test_lesson_numbers(self):
        vl, vr, s = ad.diff_drive(0.5, 1.0, 0.4, 0.8)
        self.assertAlmostEqual(vl, 0.3)
        self.assertAlmostEqual(vr, 0.7)
        self.assertEqual(s, 1.0)

    def test_skid_chi(self):
        vl, vr, s = ad.diff_drive(0.5, 1.0, 0.4, 0.8, chi=1.5)
        self.assertAlmostEqual(vl, 0.2)
        self.assertAlmostEqual(vr, 0.8)

    def test_scaling_preserves_curvature(self):
        v, w = 0.6, 2.0
        vl, vr, s = ad.diff_drive(v, w, 0.4, 0.5)
        self.assertLess(s, 1.0)
        self.assertAlmostEqual(max(abs(vl), abs(vr)), 0.5)
        v2, w2 = (vr + vl) / 2, (vr - vl) / 0.4
        self.assertAlmostEqual(w2 / v2, w / v)           # cùng độ cong κ = ω/v
        self.assertAlmostEqual(v2, s * v)

    def test_clipping_each_wheel_changes_curvature(self):
        v, w = 0.6, 2.0
        vl, vr = v - w * 0.2, v + w * 0.2
        vr_c = min(vr, 0.5)                              # cắt riêng bánh → khác κ
        w2 = (vr_c - vl) / 0.4
        v2 = (vr_c + vl) / 2
        self.assertNotAlmostEqual(w2 / v2, w / v, places=2)

    def test_spin_in_place(self):
        vl, vr, s = ad.diff_drive(0.0, 2.0, 0.4, 0.5, chi=1.5)
        self.assertAlmostEqual(vl, -vr)
        self.assertAlmostEqual(s, 0.5 / 0.6)
        self.assertAlmostEqual((vr - vl) / (1.5 * 0.4), 2.0 * s)      # ω thực hiện = 1.67 rad/s


class Mecanum(unittest.TestCase):
    def test_forward(self):
        w, s = ad.mecanum(0.5, 0.0, 0.0, 0.05, 0.2, 0.15, 100.0)
        self.assertTrue(all(abs(x - 10.0) < 1e-9 for x in w))

    def test_strafe(self):
        w, _ = ad.mecanum(0.0, 0.5, 0.0, 0.05, 0.2, 0.15, 100.0)
        self.assertEqual([round(x, 6) for x in w], [-10.0, 10.0, 10.0, -10.0])

    def test_rotate(self):
        w, _ = ad.mecanum(0.0, 0.0, 1.0, 0.05, 0.2, 0.15, 100.0)
        self.assertAlmostEqual(w[0], -7.0)
        self.assertAlmostEqual(w[1], 7.0)

    def test_scaling_keeps_direction(self):
        w, s = ad.mecanum(1.0, 0.5, 0.3, 0.05, 0.2, 0.15, 10.0)
        self.assertLess(s, 1.0)
        self.assertAlmostEqual(max(abs(x) for x in w), 10.0)
        w2, _ = ad.mecanum(1.0 * s, 0.5 * s, 0.3 * s, 0.05, 0.2, 0.15, 1e9)
        for a, b in zip(w, w2):
            self.assertAlmostEqual(a, b)


class Helpers(unittest.TestCase):
    def test_slew(self):
        self.assertAlmostEqual(ad.slew(0.0, 1.0, 0.5, 0.1), 0.05)
        self.assertAlmostEqual(ad.slew(0.0, 0.02, 0.5, 0.1), 0.02)
        self.assertAlmostEqual(ad.slew(1.0, -1.0, 2.0, 0.1), 0.8)

    def test_steer_time(self):
        d, t, dt = 0.0, 0.0, 0.02
        target = math.radians(30)
        while d < target - 1e-9:
            d = ad.slew(d, target, math.radians(60), dt)
            t += dt
        self.assertAlmostEqual(t, 0.5, delta=0.021)

    def test_deadband(self):
        self.assertAlmostEqual(ad.deadband_map(0.01, 0.1, 0.8), 0.10875)
        self.assertAlmostEqual(ad.deadband_map(0.8, 0.1, 0.8), 0.8)
        self.assertAlmostEqual(ad.deadband_map(-0.4, 0.1, 0.8), -0.45)
        self.assertEqual(ad.deadband_map(0.0, 0.1, 0.8), 0.0)

    def test_coast_distance(self):
        self.assertAlmostEqual(ad.coast_distance(0.5, 0.2, 1.0), 0.225)
        self.assertAlmostEqual(ad.coast_distance(1.0, 0.2, 1.0), 0.7)


def make(**kw):
    a = ad.Adapter(**kw)
    a.self_check_ok(0.0)
    a.enable(0.0)
    return a


class WatchdogAndFSM(unittest.TestCase):
    def test_startup_sequence(self):
        a = ad.Adapter()
        self.assertEqual(a.mode, ad.INIT)
        self.assertEqual(a.step(0.0), (0.0, 0.0))
        a.on_nav_cmd(0.0, 0.5, 0.0)                      # ở INIT/READY lệnh không có tác dụng
        self.assertEqual(a.step(0.1), (0.0, 0.0))
        a.self_check_ok(0.1)
        self.assertEqual(a.mode, ad.READY)
        self.assertFalse(a.enable(0.1) is False)
        self.assertEqual(a.mode, ad.AUTO)

    def test_tracks_command_with_slew(self):
        a = make(a_max=1.0, cmd_timeout=1.0)
        t, outs = 0.0, []
        for _ in range(100):
            a.on_nav_cmd(t, 0.5, 0.0)
            outs.append(a.step(t)[0])
            t += 0.01
        self.assertAlmostEqual(outs[10], 0.1, delta=0.011)              # tăng theo a_max = 1 m/s²
        self.assertAlmostEqual(outs[-1], 0.5, places=6)

    def test_limits_clip_and_flag(self):
        a = make(v_max=1.0, w_max=0.5, a_max=100, alpha_max=100, cmd_timeout=1.0)
        a.on_nav_cmd(0.0, 3.0, -2.0)
        a.step(0.0)
        v, w = a.step(0.01)
        self.assertEqual((v, w), (1.0, -0.5))
        self.assertIn("limited", a.flags)

    def test_reverse_limit(self):
        a = make(v_min=-0.3, a_max=100, d_max=100, cmd_timeout=1.0)
        a.on_nav_cmd(0.0, -1.0, 0.0)
        a.step(0.0)
        self.assertEqual(a.step(0.01)[0], -0.3)

    def test_watchdog_stops_and_distance_matches_formula(self):
        # lệnh cuối tại t=0 (v=0.5); timeout 0.2 s; giảm tốc d_max = 1 m/s² → đi thêm 0.5·0.2 + 0.5²/2 = 0.225 m
        a = make(a_max=1e6, d_max=1.0, cmd_timeout=0.2)
        a.on_nav_cmd(0.0, 0.5, 0.0)
        dt, t, x = 0.001, 0.0, 0.0
        a.step(t)
        for _ in range(2000):
            t += dt
            v, _ = a.step(t)
            x += v * dt
        self.assertEqual(a.step(t)[0], 0.0)
        self.assertIn("timeout", a.flags)
        self.assertAlmostEqual(x, 0.225, delta=0.01)

    def test_soft_restart_after_timeout(self):
        a = make(a_max=1.0, d_max=5.0, cmd_timeout=0.1)
        t = 0.0
        a.on_nav_cmd(t, 0.5, 0.0)
        for _ in range(100):
            a.step(t)
            t += 0.01
            a.on_nav_cmd(t, 0.5, 0.0) if t < 0.3 else None
        for _ in range(100):
            a.step(t)
            t += 0.01
        self.assertEqual(a.step(t)[0], 0.0)
        a.on_nav_cmd(t, 0.5, 0.0)
        v, _ = a.step(t + 0.01)
        self.assertLess(v, 0.02)                           # không bật thẳng lên 0.5: khởi động mềm

    def test_invalid_commands_ignored_then_fault(self):
        a = make(cmd_timeout=1.0, max_invalid=3)
        a.on_nav_cmd(0.0, 0.5, 0.0)
        self.assertFalse(a.on_nav_cmd(0.01, float("nan"), 0.0))
        self.assertEqual(a.mode, ad.AUTO)
        a.on_nav_cmd(0.02, float("inf"), 0.0)
        a.on_nav_cmd(0.03, 0.5, float("nan"))
        self.assertEqual(a.mode, ad.FAULT)
        self.assertEqual(a.step(0.04), (0.0, 0.0))

    def test_valid_command_resets_invalid_counter(self):
        a = make(cmd_timeout=1.0, max_invalid=3)
        for i in range(2):
            a.on_nav_cmd(0.0, float("nan"), 0.0)
        a.on_nav_cmd(0.0, 0.1, 0.0)
        for i in range(2):
            a.on_nav_cmd(0.0, float("nan"), 0.0)
        self.assertEqual(a.mode, ad.AUTO)

    def test_estop_latches(self):
        a = make(cmd_timeout=1.0, a_max=100)
        a.on_nav_cmd(0.0, 0.5, 0.0)
        a.step(0.0)
        a.step(0.05)
        a.estop(0.06)
        self.assertEqual(a.mode, ad.ESTOP)
        self.assertEqual(a.step(0.07), (0.0, 0.0))          # dừng ngay, không rampe
        a.on_nav_cmd(0.08, 0.5, 0.0)
        self.assertEqual(a.step(0.09), (0.0, 0.0))
        self.assertFalse(a.reset(0.1))                       # E-stop còn nhấn: không reset được
        a.release_estop()
        self.assertEqual(a.mode, ad.ESTOP)                   # nhả nút không tự chạy lại
        self.assertEqual(a.step(0.11), (0.0, 0.0))
        self.assertTrue(a.reset(0.12))
        self.assertEqual(a.mode, ad.READY)
        a.on_nav_cmd(0.13, 0.5, 0.0)
        self.assertEqual(a.step(0.14), (0.0, 0.0))           # READY chưa chạy: cần enable
        self.assertTrue(a.enable(0.15))
        self.assertEqual(a.mode, ad.AUTO)

    def test_fault_needs_explicit_reset(self):
        a = make(cmd_timeout=1.0, max_invalid=1)
        a.on_nav_cmd(0.0, float("nan"), 0.0)
        self.assertEqual(a.mode, ad.FAULT)
        a.on_nav_cmd(0.1, 0.5, 0.0)
        self.assertEqual(a.step(0.2), (0.0, 0.0))
        self.assertTrue(a.reset(0.3))
        self.assertEqual(a.mode, ad.READY)

    def test_manual_override_wins(self):
        a = make(cmd_timeout=1.0, a_max=100, d_max=100, alpha_max=100)
        a.on_nav_cmd(0.0, 0.5, 0.0)
        a.step(0.0)
        a.set_manual(0.01, True)
        self.assertEqual(a.mode, ad.MANUAL)
        a.on_manual_cmd(0.02, -0.2, 0.3)
        a.on_nav_cmd(0.02, 0.5, 0.0)
        a.step(0.02)
        v, w = a.step(0.03)
        self.assertEqual((v, w), (-0.2, 0.3))
        a.set_manual(0.04, False)
        self.assertEqual(a.mode, ad.AUTO)

    def test_manual_requires_auto(self):
        a = ad.Adapter()
        a.set_manual(0.0, True)
        self.assertEqual(a.mode, ad.INIT)

    def test_transition_log(self):
        a = make()
        a.estop(1.0)
        modes = [(f, t) for (_, f, t, _) in a.log]
        self.assertEqual(modes, [(ad.INIT, ad.READY), (ad.READY, ad.AUTO), (ad.AUTO, ad.ESTOP)])


if __name__ == "__main__":
    unittest.main()

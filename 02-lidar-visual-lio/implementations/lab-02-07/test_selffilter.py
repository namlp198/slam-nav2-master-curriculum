"""Đặc tả nghiệm thu LAB-02-07. Bạn viết selffilter.py trong cùng thư mục; chạy: python3 test_selffilter.py -v"""
import math
import unittest

import selffilter as sf
import sim_disturb as sim

H = 0.3


class GroundPhantom(unittest.TestCase):
    def test_ground_hit_range_numbers_from_lesson(self):
        self.assertAlmostEqual(sf.ground_hit_range(0.3, math.radians(3)), 5.73, 2)
        self.assertAlmostEqual(sf.ground_hit_range(0.3, math.radians(2)), 8.60, 2)
        self.assertAlmostEqual(sf.ground_hit_range(0.25, math.radians(1.5)), 9.55, 2)

    def test_simulator_agrees_with_formula(self):
        scan = sim.scan2d_pitched(H, math.radians(2.0))
        front = [r for (phi, r, fl) in scan if abs(phi) < 1e-9][0]
        self.assertAlmostEqual(front, sf.ground_hit_range(H, math.radians(2.0)), 6)

    def test_level_robot_sees_no_floor(self):
        scan = sim.scan2d_pitched(H, 0.0)
        self.assertEqual(sum(1 for s in scan if s[2]), 0)

    def test_gravity_projection_and_ground_removal(self):
        pitch = math.radians(2.0)
        scan = sim.scan2d_pitched(H, pitch)
        n_floor = sum(1 for s in scan if s[2])
        self.assertGreater(n_floor, 20)                              # "tường ma" hình vòng cung phía trước
        angles = [s[0] for s in scan]
        ranges = [s[1] for s in scan]
        pts = sf.scan_to_gravity_frame(angles, ranges, 0.0, pitch)
        # trong khung trọng lực, điểm chạm sàn có z = −h
        floor_pts = [p for p in pts if abs(p[2] + H) < 1e-6]
        self.assertEqual(len(floor_pts), n_floor)
        kept = sf.remove_ground(pts, H, 0.05)
        self.assertTrue(all(abs(p[2] + H) > 1e-6 for p in kept))     # không còn điểm sàn
        self.assertGreaterEqual(len(kept), len(pts) - n_floor - 10)   # vài điểm tường sát sàn có thể bị cắt theo tol
        self.assertGreater(len(kept), 100)                           # tường bên thật vẫn còn
        self.assertTrue(all(p[2] > -H + 0.05 for p in kept))

    def test_without_projection_phantom_wall_looks_like_obstacle(self):
        pitch = math.radians(2.0)
        scan = sim.scan2d_pitched(H, pitch)
        flat = [(r * math.cos(a), r * math.sin(a)) for (a, r, fl) in scan if fl]
        xs = [p[0] for p in flat]
        self.assertTrue(8.0 < min(xs) < 9.0)                         # vật cản ma cách ~8.6 m


class SelfFilter(unittest.TestCase):
    BOX = (-0.30, 0.30, -0.20, 0.20, 0.0, 0.30)

    def test_removes_body_points_and_keeps_far_points(self):
        pts = [(0.0, 0.0, 0.1), (0.25, 0.1, 0.2), (1.0, 0.0, 0.1), (0.0, -1.0, 0.2)]
        out = sf.box_self_filter(pts, self.BOX, 0.0)
        self.assertEqual(out, [(1.0, 0.0, 0.1), (0.0, -1.0, 0.2)])

    def test_margin_inflates_box(self):
        p_near = (0.34, 0.0, 0.1)                                    # 4 cm ngoài hộp
        p_far = (0.40, 0.0, 0.1)                                     # 10 cm ngoài hộp
        self.assertEqual(len(sf.box_self_filter([p_near], self.BOX, 0.0)), 1)
        self.assertEqual(len(sf.box_self_filter([p_near], self.BOX, 0.05)), 0)
        self.assertEqual(len(sf.box_self_filter([p_far], self.BOX, 0.05)), 1)

    def test_directional_margin(self):
        # lề trước nhỏ (không che vật cản đang tới), lề sau lớn
        front, rear = (0.34, 0.0, 0.1), (-0.34, 0.0, 0.1)
        m = (0.01, 0.08, 0.02, 0.02)
        self.assertEqual(len(sf.box_self_filter([front], self.BOX, m)), 1)
        self.assertEqual(len(sf.box_self_filter([rear], self.BOX, m)), 0)

    def test_margin_budget_formula(self):
        self.assertAlmostEqual(sf.margin_budget(0.01, 1.0, 0.02, 0.02), 0.05, 12)


class Shadows(unittest.TestCase):
    def test_removes_mixed_pixels_keeps_walls(self):
        angles, ranges, mixed = sim.make_edge_scan()
        kept = set(sf.shadow_filter(angles, ranges, 10.0))
        for k in mixed:
            self.assertNotIn(k, kept)
        far = [k for k in range(len(ranges)) if abs(k - mixed[0]) > 3]
        self.assertGreater(sum(1 for k in far if k in kept) / len(far), 0.95)


class Vibration(unittest.TestCase):
    def test_lesson_numbers(self):
        self.assertAlmostEqual(sf.transmissibility(30, 10), 0.125, 9)
        self.assertAlmostEqual(sf.transmissibility(30, 25), 2.2727, 3)     # gần cộng hưởng: khuếch đại
        self.assertGreater(sf.transmissibility(30, 25), 1.0)

    def test_choose_natural_frequency(self):
        fn = sf.choose_natural_freq(40.0, 0.1)
        self.assertAlmostEqual(fn, 40.0 / math.sqrt(11.0), 9)
        self.assertAlmostEqual(sf.transmissibility(40.0, fn), 0.1, 9)


if __name__ == '__main__':
    unittest.main()

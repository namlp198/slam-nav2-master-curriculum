"""Đặc tả nghiệm thu LAB-03-05. Bạn viết nav_metrics.py trong cùng thư mục (dùng sim_track.py có sẵn).
Chạy: python3 test_nav_metrics.py -v"""
import math
import unittest

import nav_metrics as nm
import sim_track as st


def make_controller(L, v=1.0):
    def c(pose, path):
        t = nm.lookahead_point(path, pose, L)
        return v, v * nm.pp_curvature(pose, t)
    return c


class PurePursuit(unittest.TestCase):
    def test_curvature_lesson_numbers(self):
        # bài 3.4 mục 4.2: L = 0.6, y_L = 0.05, 0.1, 0.2 → κ = 0.28, 0.56, 1.11
        for yl, want in ((0.05, 0.278), (0.1, 0.556), (0.2, 1.111)):
            target = (math.sqrt(0.6 ** 2 - yl ** 2), yl)
            self.assertAlmostEqual(nm.pp_curvature((0, 0, 0), target), want, delta=0.01)

    def test_curvature_sign_and_rotation(self):
        self.assertGreater(nm.pp_curvature((0, 0, 0), (1.0, 0.3)), 0)       # mục tiêu bên trái → rẽ trái
        self.assertLess(nm.pp_curvature((0, 0, 0), (1.0, -0.3)), 0)
        self.assertAlmostEqual(nm.pp_curvature((0, 0, 0), (1.0, 0.0)), 0.0)
        k1 = nm.pp_curvature((0, 0, 0), (1.0, 0.3))
        k2 = nm.pp_curvature((5, 5, math.pi / 2), (5 - 0.3, 5 + 1.0))       # cùng cấu hình đã xoay 90°
        self.assertAlmostEqual(k1, k2, places=9)

    def test_curvature_circle(self):
        # điểm trên đường tròn bán kính R tiếp xúc với hướng robot tại gốc → κ = 1/R
        R = 2.0
        a = 0.7
        target = (R * math.sin(a), R * (1 - math.cos(a)))
        self.assertAlmostEqual(nm.pp_curvature((0, 0, 0), target), 1 / R, places=9)

    def test_lookahead_scaling(self):
        self.assertAlmostEqual(nm.pp_lookahead(0.2, 1.5, 0.3, 0.9), 0.3)    # kẹp dưới
        self.assertAlmostEqual(nm.pp_lookahead(0.5, 1.5, 0.3, 0.9), 0.75)
        self.assertAlmostEqual(nm.pp_lookahead(1.0, 1.5, 0.3, 0.9), 0.9)    # kẹp trên
        self.assertAlmostEqual(nm.pp_lookahead(-0.5, 1.5, 0.3, 0.9), 0.75)  # dùng |v|

    def test_lookahead_point_on_line(self):
        path = st.straight_path(10.0, 0.1)
        p = nm.lookahead_point(path, (2.0, 0.0, 0.0), 1.0)
        self.assertAlmostEqual(p[0], 3.0, places=6)
        self.assertAlmostEqual(p[1], 0.0, places=6)

    def test_lookahead_point_offset(self):
        path = st.straight_path(10.0, 0.1)
        p = nm.lookahead_point(path, (2.0, 0.5, 0.0), 1.0)
        self.assertAlmostEqual(math.hypot(p[0] - 2.0, p[1] - 0.5), 1.0, places=6)
        self.assertGreater(p[0], 2.0)

    def test_lookahead_end_of_path(self):
        path = st.straight_path(5.0, 0.1)
        self.assertEqual(nm.lookahead_point(path, (4.8, 0.0, 0.0), 1.0), path[-1])


class Tracking(unittest.TestCase):
    def tail_rms(self, delay, L):
        path = st.straight_path()
        tr = st.simulate(path, make_controller(L), delay=delay)
        e = nm.cross_track([(p[1], p[2]) for p in tr], path)
        return nm.rms(e[len(e) // 3:])

    def test_converges_with_long_lookahead(self):
        self.assertLess(self.tail_rms(0.0, 1.5), 0.01)

    def test_short_lookahead_with_delay_oscillates(self):
        # bài 3.4: băng thông ≈ v/L; L = 0.3 m với trễ 0.3 s dao động mạnh, L = 1.5 m thì không
        bad, good = self.tail_rms(0.3, 0.3), self.tail_rms(0.3, 1.5)
        self.assertGreater(bad, 0.2)
        self.assertLess(good, 0.02)
        self.assertGreater(bad, 10 * good)

    def test_more_delay_is_worse_for_fixed_lookahead(self):
        self.assertLess(self.tail_rms(0.0, 0.6), self.tail_rms(0.3, 0.6))
        self.assertLess(self.tail_rms(0.3, 0.6), self.tail_rms(0.5, 0.6))

    def test_arc_tracking(self):
        arc = st.arc_path(2.0, math.pi)
        tr = st.simulate(arc, make_controller(0.6, 0.5), start=(0, 0, 0), delay=0.1)
        e = nm.cross_track([(p[1], p[2]) for p in tr], arc)
        self.assertLess(max(e), 0.05)


class PathMetrics(unittest.TestCase):
    def test_length(self):
        self.assertAlmostEqual(nm.path_length([(0, 0), (3, 4), (3, 10)]), 11.0)
        self.assertEqual(nm.path_length([(1, 1)]), 0.0)

    def test_max_curvature_circle_and_line(self):
        arc = st.arc_path(2.0, math.pi, 0.05)
        self.assertAlmostEqual(nm.max_curvature(arc), 0.5, delta=0.01)
        self.assertAlmostEqual(nm.max_curvature(st.straight_path(5.0, 0.1)), 0.0, places=9)

    def test_max_curvature_ignores_duplicates(self):
        self.assertAlmostEqual(nm.max_curvature([(0, 0), (0, 0), (1, 0), (2, 0)]), 0.0)

    def test_max_curvature_corner(self):
        # góc vuông giữa hai đoạn dài 1: đường tròn ngoại tiếp bán kính √2/2 → κ = √2
        self.assertAlmostEqual(nm.max_curvature([(0, 0), (1, 0), (1, 1)]), math.sqrt(2), places=9)

    def test_cross_track(self):
        path = [(0, 0), (10, 0)]
        d = nm.cross_track([(5, 1), (5, -2), (12, 0), (-3, 4)], path)
        self.assertEqual([round(x, 9) for x in d], [1.0, 2.0, 2.0, 5.0])

    def test_rms_and_clearance(self):
        self.assertAlmostEqual(nm.rms([3, 4]), math.sqrt(12.5))
        self.assertEqual(nm.rms([]), 0.0)
        traj = [(0, 0), (1, 0), (2, 0)]
        self.assertAlmostEqual(nm.min_clearance(traj, [(1, 1.0), (5, 5)], 0.3), 0.7)
        self.assertLess(nm.min_clearance(traj, [(1, 0.2)], 0.3), 0)


class Statistics(unittest.TestCase):
    def test_wilson_lesson_values(self):
        # bài 3.5 mục 4.6
        for k, n, lo, hi in ((18, 20, 0.70, 0.97), (19, 20, 0.76, 0.99), (20, 20, 0.84, 1.00),
                             (45, 50, 0.79, 0.96), (48, 50, 0.87, 0.99)):
            a, b = nm.wilson(k, n)
            self.assertAlmostEqual(a, lo, delta=0.006, msg=f"{k}/{n}")
            self.assertAlmostEqual(b, hi, delta=0.006, msg=f"{k}/{n}")

    def test_wilson_edges(self):
        a, b = nm.wilson(0, 10)
        self.assertEqual(a, 0.0)
        self.assertAlmostEqual(b, 0.278, delta=0.005)
        a, b = nm.wilson(10, 10)
        self.assertEqual(b, 1.0)

    def test_overlap_means_not_distinguishable(self):
        a1, b1 = nm.wilson(47, 50)
        a2, b2 = nm.wilson(49, 50)
        self.assertLess(a2, b1)            # hai khoảng chồng nhau

    def test_percentile(self):
        self.assertAlmostEqual(nm.percentile([1, 2, 3, 4, 5], 50), 3.0)
        self.assertAlmostEqual(nm.percentile([1, 2, 3, 4, 5], 95), 4.8)
        self.assertEqual(nm.percentile([7.0], 50), 7.0)

    def test_summarize_runs(self):
        runs = [{"success": True, "time": 10 + i, "length": 20.0, "e_rms": 0.05} for i in range(9)]
        runs.append({"success": False, "time": 99.0, "length": 5.0, "e_rms": 1.0})
        s = nm.summarize_runs(runs)
        self.assertEqual((s["n"], s["successes"]), (10, 9))
        self.assertAlmostEqual(s["rate"], 0.9)
        self.assertLess(s["ci_low"], 0.9)
        self.assertGreater(s["ci_high"], 0.9)
        self.assertAlmostEqual(s["time_p50"], 14.0)          # chỉ tính lần thành công
        self.assertAlmostEqual(s["e_rms_p50"], 0.05)

    def test_summarize_all_failed(self):
        s = nm.summarize_runs([{"success": False, "time": 1, "length": 1, "e_rms": 1}] * 5)
        self.assertEqual(s["rate"], 0.0)
        self.assertNotIn("time_p50", s)


if __name__ == "__main__":
    unittest.main()

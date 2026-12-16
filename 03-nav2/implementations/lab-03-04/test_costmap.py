"""Đặc tả nghiệm thu LAB-03-04. Bạn viết costmap.py trong cùng thư mục. Chạy: python3 test_costmap.py -v"""
import math
import unittest

import costmap as cm


class Inflation(unittest.TestCase):
    def test_constants(self):
        self.assertEqual((cm.FREE, cm.INSCRIBED, cm.LETHAL, cm.UNKNOWN), (0, 253, 254, 255))

    def test_regions(self):
        self.assertEqual(cm.inflation_cost(0.0, 0.3, 1.0, 3), 254)
        self.assertEqual(cm.inflation_cost(0.2, 0.3, 1.0, 3), 253)
        self.assertEqual(cm.inflation_cost(0.3, 0.3, 1.0, 3), 253)
        self.assertEqual(cm.inflation_cost(1.01, 0.3, 1.0, 3), 0)

    def test_lesson_numbers_k3(self):
        # bài 3.2 mục 4.3: r_ins = 0.30, k = 3 → 138, 56, 23, 7 (cho phép lệch 1 do làm tròn)
        for d, want in ((0.5, 138), (0.8, 56), (1.1, 23), (1.5, 7)):
            self.assertLessEqual(abs(cm.inflation_cost(d, 0.3, 2.5, 3) - want), 1, msg=f"d={d}")

    def test_lesson_numbers_k10(self):
        for d, want in ((0.5, 34), (0.8, 1.7), (1.1, 0.1)):
            self.assertLessEqual(abs(cm.inflation_cost(d, 0.3, 2.5, 10) - want), 1, msg=f"d={d}")

    def test_monotone_decreasing(self):
        prev = 255
        for i in range(31, 200):
            c = cm.inflation_cost(i * 0.01, 0.3, 2.0, 3)
            self.assertLessEqual(c, prev)
            prev = c

    def test_cliff_at_small_radius(self):
        # r_infl = 0.55, k = 3: chi phí tại biên còn ≈ 119 rồi tụt về 0 ("vách")
        edge = cm.inflation_cost(0.55, 0.3, 0.55, 3)
        self.assertLessEqual(abs(edge - 119), 1)
        self.assertEqual(cm.inflation_cost(0.56, 0.3, 0.55, 3), 0)

    def test_min_inflation_radius(self):
        self.assertAlmostEqual(cm.min_inflation_radius(0.3, 3), 0.3 + math.log(252) / 3, places=6)
        self.assertAlmostEqual(cm.min_inflation_radius(0.3, 10), 0.85, delta=0.01)
        r = cm.min_inflation_radius(0.3, 3)
        self.assertLessEqual(cm.inflation_cost(r - 1e-9, 0.3, r, 3), 1)

    def test_gap_center_cost(self):
        # cửa 0.9 m, r_ins 0.30: giữa cửa cách mỗi tường 0.45 m → 160 (k=3), 56 (k=10)
        self.assertLessEqual(abs(cm.gap_center_cost(0.9, 0.3, 2.5, 3) - 160), 1)
        self.assertLessEqual(abs(cm.gap_center_cost(0.9, 0.3, 2.5, 10) - 56), 1)
        self.assertEqual(cm.gap_center_cost(0.5, 0.3, 2.5, 3), 253)   # W/2 = 0.25 < r_ins: chặn cứng


class Grid(unittest.TestCase):
    def test_single_obstacle(self):
        g = cm.inflate(21, 21, 0.1, {(10, 10)}, 0.3, 1.0, 3)
        self.assertEqual(g[10][10], 254)
        self.assertEqual(g[10][12], 253)           # 0.2 m ≤ r_ins
        self.assertLessEqual(abs(g[10][15] - cm.inflation_cost(0.5, 0.3, 1.0, 3)), 1)
        self.assertEqual(g[0][0], 0)
        self.assertEqual(g[10][10 + 10], cm.inflation_cost(1.0, 0.3, 1.0, 3))

    def test_two_obstacles_take_max(self):
        g = cm.inflate(31, 11, 0.1, {(5, 5), (25, 5)}, 0.3, 1.0, 3)
        a = cm.inflation_cost(1.0, 0.3, 1.0, 3)
        self.assertEqual(g[5][15], a)              # cách mỗi vật 1.0 m
        g2 = cm.inflate(31, 11, 0.1, {(5, 5), (17, 5)}, 0.3, 1.0, 3)
        self.assertEqual(g2[5][11], max(cm.inflation_cost(0.6, 0.3, 1.0, 3), cm.inflation_cost(0.6, 0.3, 1.0, 3)))

    def test_wall_with_door(self):
        # tường dọc x=10, cửa hở y∈[8..12] (5 ô × 0.1 = 0.5 m... đo theo tâm ô)
        w = {(10, y) for y in range(0, 21) if not (8 <= y <= 12)}
        g = cm.inflate(21, 21, 0.1, w, 0.2, 0.6, 5)
        # tâm cửa (10, 10) cách tường gần nhất (10, 7) và (10, 13): 0.3 m
        self.assertEqual(g[10][10], cm.inflation_cost(0.3, 0.2, 0.6, 5))
        self.assertLess(g[10][10], 253)

    def test_window_cells(self):
        self.assertEqual(cm.window_cells(5, 5, 0.05), 10000)
        self.assertEqual(cm.window_cells(100, 100, 0.05), 4_000_000)


RECT = [(0.45, 0.25), (0.45, -0.25), (-0.45, -0.25), (-0.45, 0.25)]       # 0.9 × 0.5 m


class Footprint(unittest.TestCase):
    def test_radii_rectangle(self):
        r_ins, r_circ = cm.footprint_radii(RECT)
        self.assertAlmostEqual(r_ins, 0.25, places=6)
        self.assertAlmostEqual(r_circ, math.hypot(0.45, 0.25), places=6)

    def test_radii_offset_origin(self):
        # base_link ở trục sau: gốc cách đuôi 0.1 m
        poly = [(0.8, 0.25), (0.8, -0.25), (-0.1, -0.25), (-0.1, 0.25)]
        r_ins, r_circ = cm.footprint_radii(poly)
        self.assertAlmostEqual(r_ins, 0.1, places=6)
        self.assertAlmostEqual(r_circ, math.hypot(0.8, 0.25), places=6)

    def test_point_in_polygon(self):
        self.assertTrue(cm.point_in_polygon((0, 0), RECT))
        self.assertFalse(cm.point_in_polygon((0.5, 0), RECT))
        self.assertTrue(cm.point_in_polygon((0.44, 0.24), RECT))

    def test_collision_depends_on_heading(self):
        p = [(0.2, 0.4)]
        self.assertFalse(cm.footprint_collides(RECT, (0, 0, 0), p))              # cạnh dài dọc x: y chỉ tới 0.25
        self.assertTrue(cm.footprint_collides(RECT, (0, 0, math.pi / 2), p))     # xoay 90°: y tới 0.45

    def test_center_check_misses_corner(self):
        # tường thẳng x = 0.4; robot chữ nhật yaw 45°: tâm cách tường 0.4 m > r_ins nên kiểm tra tâm báo "ổn",
        # nhưng nửa bề rộng theo x là 0.45·cos45° + 0.25·sin45° = 0.495 > 0.4 → footprint thật va chạm.
        wall = [(0.4, y / 100.0) for y in range(-100, 101)]
        r_ins, r_circ = cm.footprint_radii(RECT)
        self.assertGreater(0.4, r_ins)
        self.assertLess(0.4, r_circ)
        self.assertTrue(cm.footprint_collides(RECT, (0.0, 0.0, math.pi / 4), wall))
        self.assertFalse(cm.footprint_collides(RECT, (0.0, 0.0, 0.0), [(0.46, y / 100.0) for y in range(-100, 101)]))


class Raytrace(unittest.TestCase):
    def test_bresenham(self):
        c = cm.bresenham(0, 0, 5, 0)
        self.assertEqual(c, [(i, 0) for i in range(6)])
        c = cm.bresenham(0, 0, 3, 3)
        self.assertEqual(c, [(0, 0), (1, 1), (2, 2), (3, 3)])
        self.assertEqual(cm.bresenham(2, 2, 2, 2), [(2, 2)])

    def test_mark(self):
        occ = cm.apply_observation(set(), (0, 0), [(10, 0)], 0.1, 2.5, 3.0)
        self.assertEqual(occ, {(10, 0)})

    def test_clear_after_obstacle_leaves(self):
        occ = {(5, 0)}                                       # "ô ma" từ người đã đi
        cm.apply_observation(occ, (0, 0), [(10, 0)], 0.1, 2.5, 3.0)   # tia mới xuyên qua (5,0), đập tường ở (10,0)
        self.assertNotIn((5, 0), occ)
        self.assertIn((10, 0), occ)

    def test_ghost_persists_without_ray(self):
        occ = {(5, 5)}
        cm.apply_observation(occ, (0, 0), [(10, 0)], 0.1, 2.5, 3.0)   # không có tia nào đi qua (5,5)
        self.assertIn((5, 5), occ)

    def test_clearing_disabled(self):
        occ = {(5, 0)}
        cm.apply_observation(occ, (0, 0), [(10, 0)], 0.1, 2.5, 3.0, clearing=False)
        self.assertIn((5, 0), occ)

    def test_range_limits(self):
        occ = cm.apply_observation(set(), (0, 0), [(40, 0)], 0.1, 2.5, 3.0)     # 4.0 m > obstacle_max_range
        self.assertEqual(occ, set())
        occ = {(20, 0)}                                      # 2.0 m: trong raytrace_max_range
        cm.apply_observation(occ, (0, 0), [(40, 0)], 0.1, 2.5, 3.0)
        self.assertNotIn((20, 0), occ)
        occ = {(35, 0)}                                      # 3.5 m: ngoài raytrace_max_range → không bị xóa
        cm.apply_observation(occ, (0, 0), [(40, 0)], 0.1, 2.5, 3.0)
        self.assertIn((35, 0), occ)


if __name__ == "__main__":
    unittest.main()

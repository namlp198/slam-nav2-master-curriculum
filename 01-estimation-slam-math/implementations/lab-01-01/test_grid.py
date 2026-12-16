"""Đặc tả nghiệm thu LAB-01-01. Bạn viết grid.py trong cùng thư mục; chạy: python3 test_grid.py -v"""
import math
import unittest

import grid as g


def room_scan(half=3.0, n=360, max_range=8.0):
    """Quét từ gốc tọa độ trong phòng vuông cạnh 2*half: trả (góc, khoảng cách)."""
    angs, rng = [], []
    for i in range(n):
        a = -math.pi + 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        t = min(half / abs(c) if abs(c) > 1e-9 else 1e9, half / abs(s) if abs(s) > 1e-9 else 1e9)
        angs.append(a)
        rng.append(t if t < max_range else float("inf"))
    return angs, rng


class T(unittest.TestCase):
    def test_logodds_roundtrip(self):
        self.assertAlmostEqual(g.logodds(0.7), math.log(0.7 / 0.3), 9)
        self.assertAlmostEqual(g.prob(g.logodds(0.123)), 0.123, 9)
        self.assertAlmostEqual(g.prob(0.0), 0.5, 9)

    def test_bresenham(self):
        self.assertEqual(g.bresenham(0, 0, 5, 2), [(0, 0), (1, 0), (2, 1), (3, 1), (4, 2), (5, 2)])
        self.assertEqual(g.bresenham(2, 2, 2, 2), [(2, 2)])
        self.assertEqual(g.bresenham(0, 0, 0, 3), [(0, 0), (0, 1), (0, 2), (0, 3)])
        # đảo đầu cuối: cùng tập ô, thứ tự đảo
        self.assertEqual(g.bresenham(5, 2, 0, 0), list(reversed(g.bresenham(0, 0, 5, 2))))

    def test_lesson_numbers(self):
        m = g.Grid(5, 5, 1.0)
        for _ in range(3):
            m.update_cell(2, 2, m.l_occ)
        self.assertAlmostEqual(m.l[2][2], 2.5416, 3)       # 3 × 0.847
        self.assertAlmostEqual(m.prob_at(2, 2), 0.927, 3)
        m2 = g.Grid(5, 5, 1.0)
        for _ in range(2):
            m2.update_cell(1, 1, m2.l_occ)
        self.assertAlmostEqual(m2.prob_at(1, 1), 0.845, 3)

    def test_clamping_and_recovery(self):
        m = g.Grid(3, 3, 1.0)
        for _ in range(50):
            m.update_cell(1, 1, m.l_occ)
        self.assertAlmostEqual(m.l[1][1], m.l_max, 9)       # kẹp trên
        for _ in range(8):
            m.update_cell(1, 1, m.l_free)
        self.assertGreater(m.l[1][1], 0.0)                   # 8 lần miss chưa đủ
        m.update_cell(1, 1, m.l_free)
        self.assertLess(m.l[1][1], 0.0)                      # lần thứ 9 mới lật (bài 1.8, mục 4.1)
        for _ in range(50):
            m.update_cell(1, 1, m.l_free)
        self.assertAlmostEqual(m.l[1][1], m.l_min, 9)        # kẹp dưới

    def test_world_to_cell(self):
        m = g.Grid(100, 100, 0.1, origin=(-5.0, -5.0))
        self.assertEqual(m.world_to_cell(0.0, 0.0), (50, 50))
        self.assertEqual(m.world_to_cell(-5.0, -5.0), (0, 0))
        self.assertEqual(m.world_to_cell(0.149, -0.051), (51, 49))
        self.assertIsNone(m.world_to_cell(5.01, 0.0))        # ngoài lưới

    def test_integrate_scan_room(self):
        m = g.Grid(100, 100, 0.1, origin=(-5.0, -5.0))
        angs, rng = room_scan(half=3.0)
        for _ in range(3):
            m.integrate_scan((0.0, 0.0, 0.0), angs, rng, max_range=8.0)
        c, r = m.world_to_cell(2.95, 0.0)        # ô sát tường +x (tường tại x = 3.0)
        c2, r2 = m.world_to_cell(3.05, 0.0)
        self.assertTrue(max(m.prob_at(c, r), m.prob_at(c2, r2)) > 0.9)
        c, r = m.world_to_cell(1.0, 0.0)
        self.assertLess(m.prob_at(c, r), 0.2)    # trống ở giữa
        c, r = m.world_to_cell(4.2, 0.0)
        self.assertAlmostEqual(m.l[r][c], 0.0, 9)  # sau tường: chưa biết (tia không đi tới)

    def test_pose_rotation(self):
        # robot ở (1, 0), quay 90°, một tia dọc trục x robot (= +y thế giới) trúng điểm cách 2 m
        m = g.Grid(100, 100, 0.1, origin=(-5.0, -5.0))
        m.integrate_scan((1.0, 0.0, math.pi / 2), [0.0], [2.0], max_range=8.0)
        c, r = m.world_to_cell(1.0, 2.0)
        self.assertGreater(m.l[r][c], 0.0)
        c, r = m.world_to_cell(3.0, 0.0)
        self.assertAlmostEqual(m.l[r][c], 0.0, 9)

    def test_no_return_ray_only_free(self):
        m = g.Grid(50, 50, 0.1, origin=(-2.5, -2.5))
        m.integrate_scan((0.0, 0.0, 0.0), [0.0], [float("inf")], max_range=2.0)
        self.assertTrue(all(v <= 0.0 for row in m.l for v in row))   # không có ô chiếm
        c, r = m.world_to_cell(1.0, 0.0)
        self.assertLess(m.l[r][c], 0.0)

    def test_occupancy_message_data(self):
        m = g.Grid(4, 1, 1.0)
        m.l[0] = [m.l_occ * 3, m.l_free * 3, 0.0, 0.1]
        self.assertEqual(m.to_msg_data(occ_thresh=0.65, free_thresh=0.25), [100, 0, -1, -1])
        # ô 0.1 có p ≈ 0.525: trong vùng chưa chắc chắn → -1 (nhãn 'unknown' của OccupancyGrid)


if __name__ == "__main__":
    unittest.main()

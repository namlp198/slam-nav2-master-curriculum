"""Đặc tả nghiệm thu LAB-05-03. Bạn viết traversability.py. Chạy: python3 test_traversability.py -v"""
import math
import unittest

import traversability as tv

RES = 0.1


def plane(deg, nx=9, ny=9):
    k = RES * math.tan(math.radians(deg))
    return [[i * k for i in range(nx)] for _ in range(ny)]


def flat(nx=9, ny=9):
    return [[0.0] * nx for _ in range(ny)]


class TestMaps(unittest.TestCase):
    def test_slope_plane(self):
        s = tv.slope_map(plane(10), RES)
        for j in range(9):
            for i in range(9):
                self.assertAlmostEqual(s[j][i], 10.0, places=6)

    def test_slope_flat_zero(self):
        s = tv.slope_map(flat(), RES)
        self.assertAlmostEqual(s[4][4], 0.0, places=9)

    def test_slope_unknown_neighbour_one_sided(self):
        h = plane(10)
        h[4][5] = None
        s = tv.slope_map(h, RES)
        self.assertAlmostEqual(s[4][4], 10.0, places=6)    # dùng sai phân một phía
        self.assertIsNone(s[4][5])

    def test_step_map(self):
        h = flat()
        for j in range(9):
            for i in range(5, 9):
                h[j][i] = 0.12
        s = tv.step_map(h)
        self.assertAlmostEqual(s[3][4], 0.12, places=9)
        self.assertAlmostEqual(s[3][5], 0.12, places=9)
        self.assertAlmostEqual(s[3][2], 0.0, places=9)

    def test_roughness_bump(self):
        h = flat()
        h[4][4] = 0.1
        r = tv.roughness_map(h)
        self.assertAlmostEqual(r[4][4], 0.1, places=9)
        self.assertAlmostEqual(r[4][3], 0.1 / 8, places=9)
        self.assertAlmostEqual(r[0][0], 0.0, places=9)

    def test_roughness_plane_zero(self):
        r = tv.roughness_map(plane(15))
        self.assertAlmostEqual(r[4][4], 0.0, places=9)


class TestCost(unittest.TestCase):
    def test_profiles_exist(self):
        for p in ("P-DD", "P-SS", "P-AK", "P-OM", "P-LG"):
            self.assertIn(p, tv.PROFILES)

    def test_lethal_threshold(self):
        prof = tv.PROFILES["P-DD"]
        self.assertEqual(tv.cost_cell(prof["max_slope"] + 1, 0, 0, prof), tv.LETHAL)
        self.assertLess(tv.cost_cell(prof["max_slope"] * 0.5, 0, 0, prof), 1.0)

    def test_monotone_in_slope(self):
        prof = tv.PROFILES["P-SS"]
        c = [tv.cost_cell(s, 0, 0, prof) for s in (0, 5, 10, 15)]
        self.assertEqual(c, sorted(c))
        self.assertEqual(c[0], 0.0)

    def test_worst_term_wins(self):
        prof = tv.PROFILES["P-DD"]
        a = tv.cost_cell(2, prof["max_step"] * 0.8, 0, prof)
        b = tv.cost_cell(2, 0, 0, prof)
        self.assertGreater(a, b)

    def test_profiles_differ(self):
        # dốc 15°: lethal với P-DD, đi được với P-SS và P-LG
        self.assertEqual(tv.cost_cell(15, 0, 0, tv.PROFILES["P-DD"]), tv.LETHAL)
        self.assertLess(tv.cost_cell(15, 0, 0, tv.PROFILES["P-SS"]), 1.0)
        self.assertLess(tv.cost_cell(15, 0, 0, tv.PROFILES["P-LG"]), 1.0)
        # bậc 0.10 m: lethal với P-DD/P-AK/P-OM; đi được với P-LG
        for p in ("P-DD", "P-AK", "P-OM"):
            self.assertEqual(tv.cost_cell(0, 0.10, 0, tv.PROFILES[p]), tv.LETHAL)
        self.assertLess(tv.cost_cell(0, 0.10, 0, tv.PROFILES["P-LG"]), 1.0)

    def test_unknown_inputs(self):
        self.assertIsNone(tv.cost_cell(None, 0.0, 0.0, tv.PROFILES["P-DD"]))

    def test_cost_grid(self):
        h = plane(15)
        g = tv.cost_grid(h, RES, tv.PROFILES["P-DD"])
        self.assertEqual(g[4][4], tv.LETHAL)
        g2 = tv.cost_grid(h, RES, tv.PROFILES["P-SS"])
        self.assertLess(g2[4][4], 1.0)

    def test_cost_grid_step_lethal(self):
        h = flat()
        for j in range(9):
            for i in range(5, 9):
                h[j][i] = 0.12
        g = tv.cost_grid(h, RES, tv.PROFILES["P-DD"])
        self.assertEqual(g[4][5], tv.LETHAL)
        self.assertEqual(g[4][1], 0.0)

    def test_hole_is_unknown_not_free(self):
        h = flat()
        h[4][4] = None
        g = tv.cost_grid(h, RES, tv.PROFILES["P-DD"])
        self.assertIsNone(g[4][4])


class TestBridge(unittest.TestCase):
    def test_bytes(self):
        self.assertEqual(tv.to_costmap_byte(None), 255)
        self.assertEqual(tv.to_costmap_byte(tv.LETHAL), 254)
        self.assertEqual(tv.to_costmap_byte(0.0), 0)
        self.assertEqual(tv.to_costmap_byte(0.5), 126)
        self.assertLessEqual(tv.to_costmap_byte(0.999), 252)

    def test_confidence_blend(self):
        self.assertAlmostEqual(tv.blend_confidence(0.0, 1.0, unknown_cost=0.5), 0.0, places=9)
        self.assertAlmostEqual(tv.blend_confidence(0.0, 0.0, unknown_cost=0.5), 0.5, places=9)
        self.assertEqual(tv.blend_confidence(tv.LETHAL, 0.2, unknown_cost=0.5), tv.LETHAL)
        self.assertAlmostEqual(tv.blend_confidence(0.2, 0.5, unknown_cost=0.5), 0.25, places=9)

    def test_speed_factor(self):
        self.assertEqual(tv.speed_factor(0.0), 1.0)
        self.assertEqual(tv.speed_factor(tv.LETHAL), 0.0)
        self.assertAlmostEqual(tv.speed_factor(0.5, v_min_factor=0.2), 0.6, places=9)
        self.assertEqual(tv.speed_factor(None), 0.3)


if __name__ == "__main__":
    unittest.main()

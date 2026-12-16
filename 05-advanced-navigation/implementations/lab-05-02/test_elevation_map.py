"""Đặc tả nghiệm thu LAB-05-02. Bạn viết elevation_map.py. Chạy: python3 test_elevation_map.py -v"""
import math
import unittest

import elevation_map as em
import sim_terrain as st

RES = 0.25


class TestGrid(unittest.TestCase):
    def test_index(self):
        m = em.ElevationMap(0.5, 0.0, 0.0, 10, 10)
        self.assertEqual(m.index(0.1, 0.1), (0, 0))
        self.assertEqual(m.index(2.6, 1.1), (5, 2))
        self.assertIsNone(m.index(-0.1, 0.0))
        self.assertIsNone(m.index(5.0, 0.0))

    def test_stats(self):
        m = em.ElevationMap(1.0, 0.0, 0.0, 2, 2)
        m.insert([(0.5, 0.5, 1.0), (0.4, 0.4, 3.0), (0.6, 0.6, 2.0)])
        self.assertAlmostEqual(m.height(0, 0), 2.0, places=9)
        self.assertAlmostEqual(m.height_max(0, 0), 3.0, places=9)
        self.assertAlmostEqual(m.height_min(0, 0), 1.0, places=9)
        self.assertAlmostEqual(m.variance(0, 0), 1.0, places=9)   # mẫu: ((1)²+0+(1)²)/2
        self.assertEqual(m.count(0, 0), 3)

    def test_min_count_unknown(self):
        m = em.ElevationMap(1.0, 0.0, 0.0, 2, 2, min_count=2)
        m.insert([(0.5, 0.5, 1.0)])
        self.assertIsNone(m.height(0, 0))
        m.insert([(0.6, 0.6, 1.2)])
        self.assertAlmostEqual(m.height(0, 0), 1.1, places=9)

    def test_confidence(self):
        m = em.ElevationMap(1.0, 0.0, 0.0, 2, 2)
        self.assertEqual(m.confidence(0, 0), 0.0)
        m.insert([(0.5, 0.5, 0.0)] * 12)
        self.assertGreater(m.confidence(0, 0), 0.97)
        self.assertAlmostEqual(m.confidence(0, 0), 1 - math.exp(-12 / 3.0), places=9)

    def test_insert_ignores_outside(self):
        m = em.ElevationMap(1.0, 0.0, 0.0, 2, 2)
        m.insert([(50, 50, 1.0)])
        self.assertEqual(sum(m.count(i, j) for i in range(2) for j in range(2)), 0)

    def test_to_array_shape(self):
        m = em.ElevationMap(1.0, 0.0, 0.0, 3, 2)
        a = m.to_array()
        self.assertEqual(len(a), 2)
        self.assertEqual(len(a[0]), 3)
        self.assertIsNone(a[0][0])


class TestOnTerrain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pts, cls.lab = st.sample_cloud(seed=1)
        x0, x1, y0, y1 = st.EXTENT
        cls.m = em.ElevationMap(RES, x0, y0, int((x1 - x0) / RES), int((y1 - y0) / RES), min_count=3)
        cls.m.insert(cls.pts)

    def h(self, x, y):
        i, j = self.m.index(x, y)
        return self.m.height(i, j)

    def test_flat(self):
        self.assertAlmostEqual(self.h(2.0, 0.0), 0.0, delta=0.02)

    def test_ramp(self):
        self.assertAlmostEqual(self.h(6.1, 0.0), (6.1 - 4) * math.tan(math.radians(10)), delta=0.06)

    def test_plateau(self):
        self.assertAlmostEqual(self.h(9.0, 1.0), 4 * math.tan(math.radians(10)), delta=0.02)

    def test_curb(self):
        self.assertAlmostEqual(self.h(2.0, 3.5), 0.12, delta=0.02)

    def test_hole_unknown(self):
        self.assertIsNone(self.h(12.5, 0.0))

    def test_box_height(self):
        i, j = self.m.index(10.0, -2.0)
        self.assertGreater(self.m.height_max(i, j), 4 * math.tan(math.radians(10)) + 0.45)

    def test_known_fraction(self):
        a = self.m.to_array()
        known = sum(1 for r in a for v in r if v is not None)
        total = len(a) * len(a[0])
        hole_cells = (1.0 / RES) * (2.0 / RES)
        self.assertGreater(known / total, 1 - (hole_cells + 8) / total)
        self.assertLess(known / total, 1.0)


class TestGroundSegmentation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pts, cls.lab = st.sample_cloud(seed=2)
        cls.g, cls.ng = em.segment_ground(cls.pts, RES, thresh=0.2, radius=1)

    def test_partition(self):
        self.assertEqual(len(self.g) + len(self.ng), len(self.pts))

    def test_ground_recall(self):
        gs = set(self.g)
        n = sum(1 for p, l in zip(self.pts, self.lab) if l == "ground")
        ok = sum(1 for p, l in zip(self.pts, self.lab) if l == "ground" and p in gs)
        self.assertGreater(ok / n, 0.98)

    def test_box_not_ground(self):
        gs = set(self.g)
        boxp = [p for p, l in zip(self.pts, self.lab) if l == "box"]
        bad = sum(1 for p in boxp if p in gs)
        self.assertLess(bad / len(boxp), 0.05)


if __name__ == "__main__":
    unittest.main()

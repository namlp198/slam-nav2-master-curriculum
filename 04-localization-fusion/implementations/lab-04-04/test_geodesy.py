"""Đặc tả nghiệm thu LAB-04-04. Bạn viết geodesy.py trong cùng thư mục. Chạy: python3 test_geodesy.py -v"""
import math
import unittest

import geodesy as g

HANOI = (21.0278, 105.8342, 10.0)


class Ecef(unittest.TestCase):
    def test_known_points(self):
        self.assertAlmostEqual(g.geodetic_to_ecef(0, 0, 0)[0], 6378137.0, places=3)
        x, y, z = g.geodetic_to_ecef(90, 0, 0)
        self.assertAlmostEqual(z, 6356752.314, places=2)           # bán trục ngắn b = a(1−f)
        self.assertAlmostEqual(math.hypot(x, y), 0.0, places=3)

    def test_height_adds_radially_at_equator(self):
        self.assertAlmostEqual(g.geodetic_to_ecef(0, 0, 100)[0], 6378237.0, places=3)

    def test_round_trip(self):
        for lat, lon, h in [(21.0278, 105.8342, 10), (-33.8688, 151.2093, 50), (60, 10, 0), (0.0001, 179.99, 1000), (-89, -45, -20)]:
            la, lo, hh = g.ecef_to_geodetic(*g.geodetic_to_ecef(lat, lon, h))
            self.assertAlmostEqual(la, lat, places=9)
            self.assertAlmostEqual(lo, lon, places=9)
            self.assertAlmostEqual(hh, h, places=4)


class Enu(unittest.TestCase):
    def test_origin_is_zero(self):
        for v in g.geodetic_to_enu(*HANOI, HANOI):
            self.assertAlmostEqual(v, 0.0, places=6)

    def test_north_and_east_directions(self):
        e, n, u = g.geodetic_to_enu(HANOI[0] + 1e-5, HANOI[1], HANOI[2], HANOI)
        self.assertAlmostEqual(e, 0.0, places=3)
        self.assertAlmostEqual(n, 1.107, delta=0.002)                  # 1e-5° vĩ ≈ 1.107 m tại 21°N
        e, n, u = g.geodetic_to_enu(HANOI[0], HANOI[1] + 1e-5, HANOI[2], HANOI)
        self.assertAlmostEqual(e, 1.0395, delta=0.002)                 # 1e-5° kinh ≈ 1.0395 m tại 21°N (cos φ nhỏ hơn)
        self.assertAlmostEqual(n, 0.0, places=3)

    def test_up_for_height(self):
        self.assertAlmostEqual(g.geodetic_to_enu(HANOI[0], HANOI[1], HANOI[2] + 5, HANOI)[2], 5.0, places=4)

    def test_earth_curvature_drop(self):
        # điểm cách ~10 km về phía đông thấp hơn mặt phẳng tiếp tuyến ~ d²/(2R) ≈ 7.9 m
        e, n, u = g.geodetic_to_enu(HANOI[0], HANOI[1] + 0.0965, HANOI[2], HANOI)
        self.assertAlmostEqual(e, 10031.3, delta=1.0)
        self.assertAlmostEqual(u, -7.9, delta=0.2)

    def test_round_trip(self):
        enu = (123.4, -56.7, 3.2)
        back = g.geodetic_to_enu(*g.enu_to_geodetic(enu, HANOI), HANOI)
        for a, b in zip(enu, back):
            self.assertAlmostEqual(a, b, places=5)


class Utm(unittest.TestCase):
    def test_zone(self):
        self.assertEqual(g.utm_zone(3.0), 31)
        self.assertEqual(g.utm_zone(105.8342), 48)
        self.assertEqual(g.utm_zone(-180.0), 1)
        self.assertEqual(g.utm_zone(179.99), 60)
        self.assertEqual(g.utm_central_meridian(48), 105.0)

    def test_central_meridian_equator(self):
        z, h, e, n = g.geodetic_to_utm(0.0, 3.0)
        self.assertEqual((z, h), (31, "N"))
        self.assertAlmostEqual(e, 500000.0, places=4)
        self.assertAlmostEqual(n, 0.0, places=4)

    def test_known_offsets(self):
        self.assertAlmostEqual(g.geodetic_to_utm(0.0, 4.0)[2], 611280.65, delta=0.05)    # 1° kinh tại xích đạo
        z, h, e, n = g.geodetic_to_utm(*HANOI[:2])
        self.assertEqual((z, h), (48, "N"))
        self.assertAlmostEqual(e, 586683.64, delta=0.05)
        self.assertAlmostEqual(n, 2325450.79, delta=0.05)

    def test_southern_hemisphere_false_northing(self):
        z, h, e, n = g.geodetic_to_utm(-33.8688, 151.2093)
        self.assertEqual((z, h), (56, "S"))
        self.assertGreater(n, 6.0e6)

    def test_round_trip(self):
        for lat, lon in [(21.0278, 105.8342), (-33.8688, 151.2093), (60.0, 10.0), (0.5, 3.5), (-45.0, -70.0)]:
            la, lo = g.utm_to_geodetic(*g.geodetic_to_utm(lat, lon))
            self.assertAlmostEqual(la, lat, places=9)
            self.assertAlmostEqual(lo, lon, places=9)

    def test_scale_factor_vs_enu(self):
        # khoảng cách lưới UTM = k·khoảng cách thật, k ≈ 0.9996–1.0004 trong múi
        a = g.geodetic_to_utm(*HANOI[:2])
        b = g.geodetic_to_utm(21.0287, 105.8351)
        enu = g.geodetic_to_enu(21.0287, 105.8351, HANOI[2], HANOI)
        k = math.hypot(b[2] - a[2], b[3] - a[3]) / math.hypot(enu[0], enu[1])
        self.assertAlmostEqual(k, 0.99969, delta=0.0002)


class Heights(unittest.TestCase):
    def test_geoid(self):
        self.assertAlmostEqual(g.orthometric_to_ellipsoidal(10.0, -20.0), -10.0)
        self.assertAlmostEqual(g.ellipsoidal_to_orthometric(-10.0, -20.0), 10.0)


class LeverArm(unittest.TestCase):
    def test_rot_identity(self):
        R = g.rot_zyx(0, 0, 0)
        self.assertEqual([[round(x, 12) for x in r] for r in R], [[1, 0, 0], [0, 1, 0], [0, 0, 1]])

    def test_yaw_rotation(self):
        R = g.rot_zyx(math.pi / 2, 0, 0)
        self.assertAlmostEqual(R[1][0], 1.0)
        self.assertAlmostEqual(R[0][1], -1.0)

    def test_antenna_to_base_heading(self):
        # anten ở phía trước 0.5 m, cao 1.0 m so với base; robot hướng bắc (yaw = 90° quanh Z từ trục E)
        lever = (0.5, 0.0, 1.0)
        base = g.antenna_to_base((10.0, 20.0, 5.0), g.rot_zyx(math.pi / 2, 0, 0), lever)
        self.assertAlmostEqual(base[0], 10.0, places=9)
        self.assertAlmostEqual(base[1], 19.5, places=9)
        self.assertAlmostEqual(base[2], 4.0, places=9)

    def test_ignoring_yaw_gives_error(self):
        lever = (0.5, 0.0, 0.0)
        right = g.antenna_to_base((0, 0, 0), g.rot_zyx(math.pi / 2, 0, 0), lever)
        wrong = g.antenna_to_base((0, 0, 0), g.rot_zyx(0, 0, 0), lever)
        self.assertAlmostEqual(math.hypot(right[0] - wrong[0], right[1] - wrong[1]), 0.5 * math.sqrt(2), places=9)

    def test_tilt_error(self):
        self.assertAlmostEqual(g.tilt_error(1.5, 10.0), 0.2605, places=3)
        self.assertAlmostEqual(g.tilt_error(1.5, 0.0), 0.0)

    def test_tilt_matches_rotation(self):
        lever = (0.0, 0.0, 1.5)
        base = g.antenna_to_base((0, 0, 0), g.rot_zyx(0, 0, math.radians(10)), lever)       # nghiêng 10° quanh X
        self.assertAlmostEqual(math.hypot(base[0], base[1]), g.tilt_error(1.5, 10.0), places=9)


class Quality(unittest.TestCase):
    def test_hdop(self):
        self.assertAlmostEqual(g.hdop_to_sigma(1.2, 3.0), 3.6)

    def test_horizontal_sigma(self):
        self.assertAlmostEqual(g.horizontal_sigma(0.03, 0.04), 0.05)

    def test_covariance_floor_by_fix(self):
        self.assertAlmostEqual(g.covariance_from_fix("rtk_fixed", 0.005), 0.02 ** 2)
        self.assertAlmostEqual(g.covariance_from_fix("rtk_float", 0.1), 0.3 ** 2)
        self.assertAlmostEqual(g.covariance_from_fix("rtk_float", 0.8), 0.8 ** 2)
        self.assertAlmostEqual(g.covariance_from_fix("standalone", 0.5), 9.0)
        self.assertIsNone(g.covariance_from_fix("none", 1.0))


if __name__ == "__main__":
    unittest.main()

"""Đặc tả nghiệm thu LAB-02-02. Bạn viết calib.py trong cùng thư mục; chạy: python3 test_calib.py -v"""
import math
import unittest

import calib
import sim_calib as sc

K = sc.K_TRUE
DIST = sc.DIST_TRUE


class Geometry(unittest.TestCase):
    def test_project_pinhole_example(self):
        # bài 2.3 mục 4.1: fx = fy = 600, (cx, cy) = (320, 240), X = (0.5, 0.2, 2.0) → (470, 300)
        I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        u, v = calib.project((600.0, 600.0, 320.0, 240.0), (0.0, 0.0), I, (0.0, 0.0, 0.0), (0.5, 0.2, 2.0))
        self.assertAlmostEqual(u, 470.0, 9)
        self.assertAlmostEqual(v, 300.0, 9)

    def test_radial_distortion_pulls_points_inward_for_negative_k1(self):
        I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        u0, v0 = calib.project(K, (0.0, 0.0), I, (0, 0, 0), (0.5, 0.3, 1.0))
        u1, v1 = calib.project(K, DIST, I, (0, 0, 0), (0.5, 0.3, 1.0))
        self.assertLess(math.hypot(u1 - K[2], v1 - K[3]), math.hypot(u0 - K[2], v0 - K[3]))

    def test_undistort_inverts_distortion(self):
        I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        for X in [(0.4, 0.2, 1.0), (-0.3, 0.35, 1.0), (0.0, 0.0, 1.0)]:
            ud = calib.project(K, DIST, I, (0, 0, 0), X)
            u = calib.project(K, (0.0, 0.0), I, (0, 0, 0), X)
            got = calib.undistort(K, DIST, ud)
            self.assertAlmostEqual(got[0], u[0], 6)
            self.assertAlmostEqual(got[1], u[1], 6)


class ClosedForm(unittest.TestCase):
    def setUp(self):
        self.views = sc.make_views(6, noise=0.0, seed=1, dist=(0.0, 0.0))

    def test_homography_maps_board_to_image(self):
        for vw in self.views:
            H = calib.homography_dlt(vw['obj'], vw['img'])
            for (X, Y), (u, v) in zip(vw['obj'], vw['img']):
                w = H[2][0] * X + H[2][1] * Y + H[2][2]
                pu = (H[0][0] * X + H[0][1] * Y + H[0][2]) / w
                pv = (H[1][0] * X + H[1][1] * Y + H[1][2]) / w
                self.assertAlmostEqual(pu, u, 4)
                self.assertAlmostEqual(pv, v, 4)

    def test_intrinsics_exact_without_noise_or_distortion(self):
        Hs = [calib.homography_dlt(v['obj'], v['img']) for v in self.views]
        got = calib.intrinsics_from_homographies(Hs)
        for g, t in zip(got, K):
            self.assertAlmostEqual(g, t, 3)

    def test_pose_from_homography(self):
        vw = self.views[0]
        H = calib.homography_dlt(vw['obj'], vw['img'])
        R, t = calib.pose_from_homography(K, H)
        for i in range(3):
            self.assertAlmostEqual(t[i], vw['t_true'][i], 6)
            for j in range(3):
                self.assertAlmostEqual(R[i][j], vw['R_true'][i][j], 6)

    def test_degenerate_when_all_views_fronto_parallel(self):
        views = sc.make_views(6, noise=0.0, seed=2, tilt_deg=0.0, dist=(0.0, 0.0))
        # mặt phẳng song song nhau: nên báo suy biến (ValueError) hoặc trả K sai rõ rệt
        try:
            Hs = [calib.homography_dlt(v['obj'], v['img']) for v in views]
            got = calib.intrinsics_from_homographies(Hs)
            bad = max(abs(a - b) for a, b in zip(got, K)) > 5.0
        except ValueError:
            bad = True
        self.assertTrue(bad)


class FullCalibration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train = sc.make_views(10, noise=0.0, seed=3)
        cls.res0 = calib.calibrate(cls.train)
        cls.train_n = sc.make_views(10, noise=0.3, seed=4)
        cls.resn = calib.calibrate(cls.train_n)
        cls.test_n = sc.make_views(8, noise=0.3, seed=104)

    def test_noise_free_recovers_everything(self):
        r = self.res0
        for g, t in zip(r['K'], K):
            self.assertAlmostEqual(g, t, delta=0.05)
        self.assertAlmostEqual(r['dist'][0], DIST[0], delta=2e-3)
        self.assertAlmostEqual(r['dist'][1], DIST[1], delta=1e-2)
        self.assertLess(r['rms'], 0.02)

    def test_noisy_intrinsics_within_two_percent(self):
        r = self.resn
        self.assertLess(abs(r['K'][0] - K[0]) / K[0], 0.02)
        self.assertLess(abs(r['K'][1] - K[1]) / K[1], 0.02)
        self.assertLess(abs(r['K'][2] - K[2]), 12.0)
        self.assertLess(abs(r['K'][3] - K[3]), 12.0)

    def test_rms_reflects_noise_level(self):
        # nhiễu 0.3 px mỗi trục ⇒ RMS vector ≈ 0.3·√2 ≈ 0.42 (hơi nhỏ hơn vì tham số hấp thụ một phần)
        self.assertGreater(self.resn['rms'], 0.25)
        self.assertLess(self.resn['rms'], 0.8)

    def test_heldout_rms_is_honest(self):
        h = calib.heldout_rms(self.resn['K'], self.resn['dist'], self.test_n)
        self.assertLess(h, 1.1)
        self.assertGreater(h, 0.25)

    def test_tilted_views_matter(self):
        errs = {}
        for tilt in (0.0, 35.0):
            try:
                r = calib.calibrate(sc.make_views(8, noise=0.3, seed=5, tilt_deg=tilt))
                errs[tilt] = abs(r['K'][0] - K[0]) + abs(r['K'][1] - K[1])
            except ValueError:
                errs[tilt] = float('inf')
        self.assertLess(errs[35.0], errs[0.0])


if __name__ == '__main__':
    unittest.main()

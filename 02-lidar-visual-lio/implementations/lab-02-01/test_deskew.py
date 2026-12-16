"""Đặc tả nghiệm thu LAB-02-01. Bạn viết deskew.py trong cùng thư mục; chạy: python3 test_deskew.py -v"""
import math
import random
import unittest

import geo3d as g3
import mini_linalg as ml
import deskew as dk
import sim_lidar as sim

XI = (0.0, 0.0, math.radians(90), 1.0, 0.0, 0.0)     # quay 90°/s và tiến 1 m/s trong khung thân


def world_residual(points_ref, xi, t_ref):
    """Đưa điểm (đã ở khung cảm biến tại t_ref) về thế giới; trả RMS khoảng cách tới mặt phòng."""
    R, p = sim.pose_at(xi, t_ref)
    s = 0.0
    for (x, y, z) in points_ref:
        w = g3.vadd(ml.matvec(R, [x, y, z]), p)
        s += sim.box_distance(w) ** 2
    return math.sqrt(s / len(points_ref))


class TimeConventions(unittest.TestCase):
    def test_absolute_times_all_conventions(self):
        cloud = sim.scan(XI)
        truth = [p[3] for p in cloud]
        for conv in sim.CONVENTIONS:
            ts, stamp = sim.emit(cloud, conv)
            got = dk.absolute_times(ts, stamp, sim.PERIOD)
            self.assertEqual(len(got), len(truth))
            err = max(abs(a - b) for a, b in zip(got, truth))
            self.assertLess(err, 1e-6, conv)


class CloudCheck(unittest.TestCase):
    def test_clean_cloud(self):
        cloud = sim.scan(XI)
        rep = dk.check_cloud(cloud, sim.PERIOD, rmin=0.3, rmax=40.0)
        self.assertEqual(rep['n_total'], len(cloud))
        self.assertEqual(rep['n_invalid'], 0)
        self.assertTrue(rep['monotonic'])
        self.assertAlmostEqual(rep['span'], sim.PERIOD, delta=0.002)
        self.assertEqual(rep['rings'], list(range(8)))

    def test_counts_invalid_points(self):
        cloud = list(sim.scan(XI))
        cloud[10] = (float('nan'), 0.0, 0.0, cloud[10][3], 0)
        cloud[20] = (0.0, 0.0, 0.0, cloud[20][3], 1)             # r = 0 < rmin
        cloud[30] = (100.0, 0.0, 0.0, cloud[30][3], 2)           # r > rmax
        rep = dk.check_cloud(cloud, sim.PERIOD, rmin=0.3, rmax=40.0)
        self.assertEqual(rep['n_invalid'], 3)
        self.assertEqual(rep['n_valid'], len(cloud) - 3)

    def test_detects_non_monotonic_time(self):
        cloud = list(sim.scan(XI))
        random.Random(1).shuffle(cloud)
        rep = dk.check_cloud(cloud, sim.PERIOD, rmin=0.3, rmax=40.0)
        self.assertFalse(rep['monotonic'])


class SE3(unittest.TestCase):
    def test_pure_translation_and_rotation(self):
        R, t = dk.se3_exp((0, 0, 0, 1.0, 2.0, 3.0))
        for i in range(3):
            self.assertAlmostEqual(t[i], (1.0, 2.0, 3.0)[i], 12)
            for j in range(3):
                self.assertAlmostEqual(R[i][j], 1.0 if i == j else 0.0, 12)
        R, t = dk.se3_exp((0.1, -0.2, 0.3, 0, 0, 0))
        Rg = ml.so3_exp([0.1, -0.2, 0.3])
        for i in range(3):
            self.assertAlmostEqual(t[i], 0.0, 12)
            for j in range(3):
                self.assertAlmostEqual(R[i][j], Rg[i][j], 12)

    def test_one_parameter_group(self):
        xi = (0.2, -0.1, 0.8, 1.0, 0.3, -0.2)
        R1, t1 = dk.se3_exp(xi)
        R2, t2 = dk.se3_exp(tuple(2 * x for x in xi))
        Rc = ml.matmul(R1, R1)
        tc = g3.vadd(ml.matvec(R1, t1), t1)
        for i in range(3):
            self.assertAlmostEqual(tc[i], t2[i], 10)
            for j in range(3):
                self.assertAlmostEqual(Rc[i][j], R2[i][j], 10)

    def test_matches_simulator_pose(self):
        R, p = sim.pose_at(XI, sim.T0 + 0.07)
        R2, t2 = dk.se3_exp(tuple(0.07 * x for x in XI))
        for i in range(3):
            self.assertAlmostEqual(p[i], t2[i], 10)


class Deskew(unittest.TestCase):
    def setUp(self):
        self.cloud = sim.scan(XI)
        self.t_end = max(p[3] for p in self.cloud)
        self.t_start = min(p[3] for p in self.cloud)

    def raw_xyz(self):
        return [(x, y, z) for (x, y, z, t, r) in self.cloud]

    def test_undeskewed_scan_is_visibly_distorted(self):
        # không deskew: coi mọi điểm đo cùng lúc tại t_end
        self.assertGreater(world_residual(self.raw_xyz(), XI, self.t_end), 0.03)

    def test_twist_deskew_to_end(self):
        out = dk.deskew_twist(self.cloud, XI, self.t_end)
        xyz = [(p[0], p[1], p[2]) for p in out]
        self.assertLess(world_residual(xyz, XI, self.t_end), 1e-6)

    def test_twist_deskew_to_start(self):
        out = dk.deskew_twist(self.cloud, XI, self.t_start)
        xyz = [(p[0], p[1], p[2]) for p in out]
        self.assertLess(world_residual(xyz, XI, self.t_start), 1e-6)

    def test_preserves_time_and_ring(self):
        out = dk.deskew_twist(self.cloud, XI, self.t_end)
        self.assertEqual([p[3:] for p in out], [p[3:] for p in self.cloud])

    def test_wrong_time_origin_is_worse(self):
        # bẫy bài 2.1 mục 4.6: coi thời gian từng điểm là "offset từ đầu" nhưng lại cộng sai gốc một chu kỳ
        shifted = [(x, y, z, t + sim.PERIOD, r) for (x, y, z, t, r) in self.cloud]
        good = dk.deskew_twist(self.cloud, XI, self.t_end)
        bad = dk.deskew_twist(shifted, XI, self.t_end + sim.PERIOD * 0.0)
        g = world_residual([(p[0], p[1], p[2]) for p in good], XI, self.t_end)
        b = world_residual([(p[0], p[1], p[2]) for p in bad], XI, self.t_end)
        self.assertGreater(b, 100 * (g + 1e-9))

    def test_interp_deskew_close_to_exact(self):
        Ra, pa = sim.pose_at(XI, self.t_start)
        Rb, pb = sim.pose_at(XI, self.t_end)
        out = dk.deskew_interp(self.cloud, Ra, pa, self.t_start, Rb, pb, self.t_end, self.t_end)
        res = world_residual([(p[0], p[1], p[2]) for p in out], XI, self.t_end)
        self.assertLess(res, 0.01)                        # nội suy tuyến tính vị trí có sai số cung/dây (~2 mm)
        self.assertGreater(world_residual(self.raw_xyz(), XI, self.t_end), 3 * res)

    def test_slerp_endpoints_and_midpoint(self):
        Ra, pa = ml.eye(3), [0.0, 0.0, 0.0]
        Rb, pb = ml.so3_exp([0, 0, math.radians(40)]), [2.0, 0.0, 0.0]
        R, p = dk.slerp_pose(Ra, pa, 0.0, Rb, pb, 1.0, 0.5)
        self.assertAlmostEqual(p[0], 1.0, 12)
        self.assertAlmostEqual(math.degrees(ml.so3_log(R)[2]), 20.0, 9)
        R, p = dk.slerp_pose(Ra, pa, 0.0, Rb, pb, 1.0, 1.0)
        self.assertAlmostEqual(math.degrees(ml.so3_log(R)[2]), 40.0, 9)


if __name__ == '__main__':
    unittest.main()

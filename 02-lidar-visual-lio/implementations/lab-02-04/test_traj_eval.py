"""Đặc tả nghiệm thu LAB-02-04 (và công cụ đánh giá dùng lại ở LAB-02-06). Bạn viết traj_eval.py trong cùng thư mục.
Chạy: python3 test_traj_eval.py -v"""
import math
import random
import unittest

import geo3d as g3
import mini_linalg as ml
import sim_traj as sim
import traj_eval as ev

RT = ml.so3_exp([0.1, -0.2, 0.7])
TT = [3.0, -2.0, 1.0]


class IO(unittest.TestCase):
    def test_parse_roundtrip_and_comments(self):
        gt = sim.make_gt(20)
        text = '# timestamp tx ty tz qx qy qz qw\n\n' + sim.to_tum(gt)
        got = ev.parse_tum(text)
        self.assertEqual(len(got), 20)
        self.assertAlmostEqual(got[5][0], gt[5][0], 5)
        for a, b in zip(got[5][1], gt[5][1]):
            self.assertAlmostEqual(a, b, 7)

    def test_quaternion_order_is_xyzw(self):
        s2 = math.sqrt(0.5)
        got = ev.parse_tum('1.0 0 0 0 0 0 %f %f\n' % (s2, s2))
        R = g3.quat_to_R(got[0][2])                       # quay 90° quanh z
        self.assertAlmostEqual(R[0][1], -1.0, 5)
        self.assertAlmostEqual(R[1][0], 1.0, 5)

    def test_bad_line_raises(self):
        with self.assertRaises(ValueError):
            ev.parse_tum('1.0 2.0 3.0\n')


class Association(unittest.TestCase):
    def test_nearest_within_max_diff(self):
        gt = [(0.02 * k, (0, 0, 0), (0, 0, 0, 1)) for k in range(500)]
        est = [(0.1 * k + 0.004, (0, 0, 0), (0, 0, 0, 1)) for k in range(90)]
        pairs = ev.associate(est, gt, 0.01)
        self.assertEqual(len(pairs), 90)
        for i, j in pairs:
            self.assertLessEqual(abs(est[i][0] - gt[j][0]), 0.01 + 1e-12)

    def test_drops_when_too_far_and_applies_offset(self):
        gt = [(0.1 * k, (0, 0, 0), (0, 0, 0, 1)) for k in range(50)]
        est = [(0.1 * k + 0.035, (0, 0, 0), (0, 0, 0, 1)) for k in range(50)]
        self.assertEqual(len(ev.associate(est, gt, 0.01)), 0)
        self.assertEqual(len(ev.associate(est, gt, 0.01, t_offset=-0.035)), 50)

    def test_each_gt_used_once(self):
        gt = [(0.0, (0, 0, 0), (0, 0, 0, 1)), (1.0, (0, 0, 0), (0, 0, 0, 1))]
        est = [(0.01, (0, 0, 0), (0, 0, 0, 1)), (0.02, (0, 0, 0), (0, 0, 0, 1))]
        pairs = ev.associate(est, gt, 0.1)
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0], (0, 0))                # giữ cặp gần nhất


class Alignment(unittest.TestCase):
    def test_umeyama_recovers_rigid_and_similarity(self):
        rng = random.Random(1)
        P = [[rng.uniform(-5, 5) for _ in range(3)] for _ in range(30)]
        for c in (1.0, 0.8):
            Q = [g3.vadd([c * x for x in ml.matvec(RT, p)], TT) for p in P]
            cc, R, t = ev.umeyama(P, Q, with_scale=(c != 1.0))
            self.assertAlmostEqual(cc, c, 8)
            for i in range(3):
                self.assertAlmostEqual(t[i], TT[i], 7)
                for j in range(3):
                    self.assertAlmostEqual(R[i][j], RT[i][j], 7)

    def test_rotation_is_proper(self):
        rng = random.Random(2)
        P = [[rng.uniform(-5, 5) for _ in range(3)] for _ in range(10)]
        Q = [[x, y, -z] for x, y, z in P]                 # phản xạ: nghiệm vẫn phải det = +1
        c, R, t = ev.umeyama(P, Q)
        det = (R[0][0] * (R[1][1] * R[2][2] - R[1][2] * R[2][1]) - R[0][1] * (R[1][0] * R[2][2] - R[1][2] * R[2][0])
               + R[0][2] * (R[1][0] * R[2][1] - R[1][1] * R[2][0]))
        self.assertAlmostEqual(det, 1.0, 8)


class ATE(unittest.TestCase):
    def setUp(self):
        self.gt = sim.make_gt(400)

    def test_rigid_transform_gives_zero_after_alignment(self):
        est = sim.transform(self.gt, RT, TT)
        r = ev.ate(est, self.gt, 'se3')
        self.assertLess(r['rmse'], 1e-6)
        self.assertLess(r['rot_rmse_deg'], 1e-4)
        self.assertGreater(ev.ate(est, self.gt, 'none')['rmse'], 1.0)

    def test_noise_level(self):
        est = sim.add_noise(sim.transform(self.gt, RT, TT), 0.05, seed=3)
        r = ev.ate(est, self.gt, 'se3')
        self.assertAlmostEqual(r['rmse'], 0.05 * math.sqrt(3), delta=0.012)
        self.assertGreaterEqual(r['max'], r['median'])

    def test_known_value_symmetric_errors(self):
        gt = [(float(i), p, (0, 0, 0, 1)) for i, p in enumerate([(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0)])]
        est = [(t, (p[0] + e[0], p[1] + e[1], 0.0), q) for (t, p, q), e in
               zip(gt, [(0.1, 0.1), (-0.1, 0.1), (-0.1, -0.1), (0.1, -0.1)])]
        r = ev.ate(est, gt, 'none')
        self.assertAlmostEqual(r['rmse'], 0.1 * math.sqrt(2), 9)

    def test_sim3_hides_scale_error_se3_does_not(self):
        # bài 2.6 mục 4.3: đường thẳng 100 m co 0.9 lần
        gt = sim.make_line()
        est = sim.transform(gt, ml.eye(3), [0.0, 0.0, 0.0], scale=0.9)
        self.assertLess(ev.ate(est, gt, 'sim3')['rmse'], 1e-6)
        self.assertAlmostEqual(ev.ate(est, gt, 'se3')['rmse'], 2.887, delta=0.02)

    def test_yaw4_does_not_hide_tilt_but_se3_does(self):
        tilt = ml.so3_exp([math.radians(6), 0, 0])
        est = sim.transform(self.gt, tilt, [0.0, 0.0, 0.0])
        self.assertLess(ev.ate(est, self.gt, 'se3')['rmse'], 1e-6)
        self.assertGreater(ev.ate(est, self.gt, 'yaw4')['rmse'], 0.5)
        yaw = ml.so3_exp([0, 0, 1.0])
        est2 = sim.transform(self.gt, yaw, TT)
        self.assertLess(ev.ate(est2, self.gt, 'yaw4')['rmse'], 1e-6)

    def test_drift_makes_ate_grow_with_length(self):
        short = sim.make_gt(200)
        long_ = sim.make_gt(400)
        a = ev.ate(sim.odometry_with_yaw_bias(short, 0.002), short, 'se3')['rmse']
        b = ev.ate(sim.odometry_with_yaw_bias(long_, 0.002), long_, 'se3')['rmse']
        self.assertGreater(b, 1.5 * a)


class RPE(unittest.TestCase):
    def test_rigid_transform_has_zero_rpe(self):
        gt = sim.make_gt(300)
        est = sim.transform(gt, RT, TT)
        r = ev.rpe(est, gt, 10, unit='frames')
        self.assertLess(r['trans_rmse'], 1e-7)
        self.assertLess(r['rot_rmse_deg'], 1e-4)

    def test_scale_error_shows_in_rpe(self):
        gt = sim.make_line()
        est = sim.transform(gt, ml.eye(3), [0.0, 0.0, 0.0], scale=0.9)
        r = ev.rpe(est, gt, 10.0, unit='m')
        self.assertAlmostEqual(r['trans_rmse'], 1.0, delta=0.02)
        self.assertAlmostEqual(r['drift_pct'], 10.0, delta=0.2)

    def test_yaw_bias_rotation_error_matches_delta(self):
        gt = sim.make_gt(300)
        bias = 0.002
        est = sim.odometry_with_yaw_bias(gt, bias)
        r = ev.rpe(est, gt, 5, unit='frames')
        self.assertAlmostEqual(r['rot_rmse_deg'], math.degrees(5 * bias), delta=0.02)

    def test_rpe_independent_of_global_frame(self):
        gt = sim.make_gt(300)
        est = sim.odometry_with_yaw_bias(gt, 0.003)
        a = ev.rpe(est, gt, 20, unit='frames')['trans_rmse']
        b = ev.rpe(sim.transform(est, RT, TT), gt, 20, unit='frames')['trans_rmse']
        self.assertAlmostEqual(a, b, 7)


if __name__ == '__main__':
    unittest.main()

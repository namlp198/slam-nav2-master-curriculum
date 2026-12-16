"""Đặc tả nghiệm thu LAB-02-05. Bạn viết li_calib.py trong cùng thư mục; chạy: python3 test_li_calib.py -v"""
import math
import unittest

import geo3d as g3
import li_calib as lc
import mini_linalg as ml
import sim_li as sim

R_IL = ml.so3_exp([0.3, -0.2, 1.5])


def angle_deg(R1, R2):
    return math.degrees(g3.rot_angle(ml.matmul(ml.transpose(R1), R2)))


class OmegaFromRotations(unittest.TestCase):
    def test_constant_rate(self):
        w = (0.2, -0.4, 0.9)
        rots = [(0.1 * k, ml.so3_exp([x * 0.1 * k for x in w])) for k in range(20)]
        out = lc.omega_from_rotations(rots)
        self.assertEqual(len(out), 19)
        self.assertAlmostEqual(out[3][0], 0.35, 12)
        for a, b in zip(out[3][1], w):
            self.assertAlmostEqual(a, b, 9)


class TimeOffset(unittest.TestCase):
    def _estimate(self, t_d, **kw):
        imu, lidar, _ = sim.make_data(R_IL, t_d, **kw)
        return lc.estimate_time_offset(imu, lc.omega_from_rotations(lidar))

    def test_noise_free_various_offsets(self):
        for t_d in (-0.04, 0.0, 0.023, 0.06):
            self.assertAlmostEqual(self._estimate(t_d), t_d, delta=0.001, msg=str(t_d))

    def test_noisy(self):
        for seed in (1, 2, 3):
            est = self._estimate(0.023, sig_g=0.01, sig_rot=0.002, seed=seed)
            self.assertAlmostEqual(est, 0.023, delta=0.002)

    def test_works_even_with_yaw_only_motion(self):
        # ‖ω‖ không phụ thuộc extrinsic quay ⇒ ước lượng được cả khi chỉ quay một trục
        self.assertAlmostEqual(self._estimate(0.03, axes='yaw'), 0.03, delta=0.002)


class Excitation(unittest.TestCase):
    def test_full_vs_yaw_only(self):
        imu_f, lid_f, _ = sim.make_data(R_IL, 0.0)
        imu_y, lid_y, _ = sim.make_data(R_IL, 0.0, axes='yaw')
        wf = [w for _, w in lc.omega_from_rotations(lid_f)]
        wy = [w for _, w in lc.omega_from_rotations(lid_y)]
        ef, ey = lc.excitation(wf), lc.excitation(wy)
        self.assertAlmostEqual(sum(ef), 1.0, 9)
        self.assertGreater(ef[2], 0.02)
        self.assertLess(ey[1], 1e-9)
        self.assertTrue(lc.has_enough_excitation(wf))
        self.assertFalse(lc.has_enough_excitation(wy))


class ExtrinsicRotation(unittest.TestCase):
    def test_noise_free_with_known_offset(self):
        imu, lidar, tr = sim.make_data(R_IL, 0.023)
        got = lc.estimate_extrinsic_rotation(imu, lc.omega_from_rotations(lidar), 0.023)
        self.assertLess(angle_deg(got, R_IL), 0.5)

    def test_noisy(self):
        errs = []
        for seed in (1, 2, 3):
            imu, lidar, _ = sim.make_data(R_IL, 0.023, sig_g=0.01, sig_rot=0.002, seed=seed)
            lw = lc.omega_from_rotations(lidar)
            t_d = lc.estimate_time_offset(imu, lw)
            errs.append(angle_deg(lc.estimate_extrinsic_rotation(imu, lw, t_d), R_IL))
        self.assertLess(max(errs), 1.0)

    def test_ignoring_time_offset_hurts(self):
        imu, lidar, _ = sim.make_data(R_IL, 0.06)
        lw = lc.omega_from_rotations(lidar)
        good = angle_deg(lc.estimate_extrinsic_rotation(imu, lw, 0.06), R_IL)
        bad = angle_deg(lc.estimate_extrinsic_rotation(imu, lw, 0.0), R_IL)
        self.assertGreater(bad, 3 * good)

    def test_refuses_yaw_only_data(self):
        imu, lidar, _ = sim.make_data(R_IL, 0.0, axes='yaw')
        with self.assertRaises(ValueError):
            lc.estimate_extrinsic_rotation(imu, lc.omega_from_rotations(lidar), 0.0)


if __name__ == '__main__':
    unittest.main()

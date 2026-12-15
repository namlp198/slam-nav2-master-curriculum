import math, unittest, itertools
import rot

def mat_close(A, B, tol): return all(abs(A[i][j] - B[i][j]) < tol for i in range(3) for j in range(3))

class T(unittest.TestCase):
    def test_roundtrip_rpy_matrix(self):
        for r, p, y in itertools.product((-1.0, 0.0, 0.7), (-1.2, 0.0, 1.2), (-3.0, 0.5, 3.0)):
            r2, p2, y2 = rot.matrix_to_rpy(rot.rpy_to_matrix(r, p, y))
            self.assertAlmostEqual(r, r2, 9); self.assertAlmostEqual(p, p2, 9); self.assertAlmostEqual(y, y2, 9)

    def test_roundtrip_quat(self):
        for r, p, y in itertools.product((-1.0, 0.3), (-1.2, 0.4), (-3.0, 2.5)):
            q = rot.rpy_to_quat(r, p, y)
            self.assertTrue(mat_close(rot.quat_to_matrix(q), rot.rpy_to_matrix(r, p, y), 1e-12))
            q2 = rot.matrix_to_quat(rot.quat_to_matrix(q))
            self.assertLess(rot.rot_distance(rot.quat_to_matrix(q), rot.quat_to_matrix(q2)), 1e-9)

    def test_q_and_minus_q_same_rotation(self):
        q = rot.rpy_to_quat(0.3, 0.2, 0.1); mq = tuple(-c for c in q)
        self.assertTrue(mat_close(rot.quat_to_matrix(q), rot.quat_to_matrix(mq), 1e-12))

    def test_gimbal_lock_rotation_preserved(self):
        for sgn in (1, -1):
            R1 = rot.rpy_to_matrix(0.4, sgn * math.pi / 2, 0.9)
            r, p, y = rot.matrix_to_rpy(R1)
            self.assertAlmostEqual(p, sgn * math.pi / 2, 6)
            self.assertLess(rot.rot_distance(R1, rot.rpy_to_matrix(r, p, y)), 1e-6)

    def test_euler_ill_conditioned_near_gimbal(self):
        # Xoay thêm 1e-6 rad; ở pitch ~ 90° góc Euler nhảy ~6e-3 rad (gấp ~6000 lần), còn rot_distance vẫn ~1e-6
        R1 = rot.rpy_to_matrix(0.0, math.radians(89.99), 0.0)
        R2 = rot.matmul(R1, rot.rz(1e-6))   # xoay 1e-6 rad quanh trục z của thân
        a, b = rot.matrix_to_rpy(R1), rot.matrix_to_rpy(R2)
        self.assertLess(rot.rot_distance(R1, R2), 2e-6)
        self.assertGreater(max(abs(a[0] - b[0]), abs(a[2] - b[2])), 1e-3)

    def test_compose_order(self):
        qz = rot.axis_angle_to_quat((0, 0, 1), math.pi / 2); qx = rot.axis_angle_to_quat((1, 0, 0), math.pi / 2)
        R = rot.quat_to_matrix(rot.quat_mul(qz, qx))                    # quay x trước, z sau
        self.assertTrue(mat_close(R, rot.matmul(rot.rz(math.pi / 2), rot.rx(math.pi / 2)), 1e-12))

    def test_slerp_midpoint(self):
        a = rot.axis_angle_to_quat((0, 0, 1), 0.0); b = rot.axis_angle_to_quat((0, 0, 1), math.pi / 2)
        _, ang = rot.quat_to_axis_angle(rot.quat_slerp(a, b, 0.5))
        self.assertAlmostEqual(ang, math.pi / 4, 9)

    def test_axis_angle_roundtrip(self):
        ax, ang = rot.quat_to_axis_angle(rot.axis_angle_to_quat((1, 2, 2), 1.0))
        self.assertAlmostEqual(ang, 1.0, 9); self.assertAlmostEqual(ax[0], 1 / 3, 9)

unittest.main()

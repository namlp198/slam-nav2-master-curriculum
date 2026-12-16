"""Đặc tả nghiệm thu LAB-02-08 ☆. Bạn viết degeneracy.py trong cùng thư mục; chạy: python3 test_degeneracy.py -v"""
import math
import unittest

import degeneracy as dg
import mini_linalg as ml
import sim_scene3d as sc

L = 10.0                # độ dài đặc trưng để chuẩn hóa quay/tịnh tiến
TAU = 3e-3


def scene(name, noise=0.0, seed=1, n=200):
    return sc.sample_scene(name, n, seed, noise)


class Hessian(unittest.TestCase):
    def test_symmetric_psd_and_trace(self):
        P, N = scene('room')
        H = dg.hessian6(P, N)
        for i in range(6):
            for j in range(6):
                self.assertAlmostEqual(H[i][j], H[j][i], 9)
        vals, _ = ml.eig_sym(H)
        self.assertGreater(min(vals), -1e-9)
        cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
        tr = sum(sum(c ** 2 for c in cross(p, n)) + 1.0 for p, n in zip(P, N))
        self.assertAlmostEqual(sum(H[i][i] for i in range(6)), tr, 6)

    def test_row_matches_lesson_for_single_point(self):
        # bài 1.7: hàng a = [(p × n)ᵀ, nᵀ]; với p = (2,0,0), n = (0,1,0): p × n = (0,0,2)
        H = dg.hessian6([(2.0, 0.0, 0.0)], [(0.0, 1.0, 0.0)])
        a = [0, 0, 2.0, 0, 1.0, 0]
        for i in range(6):
            for j in range(6):
                self.assertAlmostEqual(H[i][j], a[i] * a[j], 12)


class Detection(unittest.TestCase):
    def labels(self, name, noise=0.0):
        P, N = scene(name, noise)
        d = dg.degenerate_directions(dg.hessian6(P, N), L, TAU)
        return sorted(dg.describe_direction(v) for r, v in d)

    def test_corridor_slides_along_x(self):
        self.assertEqual(self.labels('corridor'), ['tx'])
        self.assertEqual(self.labels('corridor', 0.02), ['tx'])

    def test_open_field_loses_two_translations_and_yaw(self):
        self.assertEqual(self.labels('open_field'), ['rz', 'tx', 'ty'])
        self.assertEqual(len(self.labels('open_field', 0.02)), 3)

    def test_closed_room_is_fully_constrained(self):
        self.assertEqual(self.labels('room'), [])
        self.assertEqual(self.labels('room', 0.02), [])

    def test_pillar_is_weak_but_much_better_than_bare_corridor(self):
        def ratio(name, noise):
            P, N = scene(name, noise)
            vals, _ = ml.eig_sym(dg.normalize_hessian(dg.hessian6(P, N), L))
            return vals[-1] / vals[0]
        self.assertGreater(ratio('corridor_pillar', 0.02), 5 * ratio('corridor', 0.02))
        self.assertGreater(ratio('corridor_pillar', 0.0), 1e-3)

    def test_direction_vector_is_unit_and_along_corridor(self):
        P, N = scene('corridor')
        (r, v), = dg.degenerate_directions(dg.hessian6(P, N), L, TAU)
        self.assertAlmostEqual(math.sqrt(sum(x * x for x in v)), 1.0, 9)
        self.assertGreater(abs(v[3]), 0.999)

    def test_ratio_depends_on_scaling_choice(self):
        # tỉ số λ_min/λ_max không bất biến theo đơn vị quay/tịnh tiến: phải cố định L trước khi đặt ngưỡng
        P, N = scene('room')
        H = dg.hessian6(P, N)
        v1, _ = ml.eig_sym(dg.normalize_hessian(H, 1.0))
        vL, _ = ml.eig_sym(dg.normalize_hessian(H, L))
        self.assertGreater(max(v1[-1] / v1[0], vL[-1] / vL[0]) / min(v1[-1] / v1[0], vL[-1] / vL[0]), 1.5)


class ResidualIsBlind(unittest.TestCase):
    def test_sliding_along_corridor_leaves_residuals_zero(self):
        P, N = scene('corridor')
        r = dg.residual_after_shift(P, N, (0.8, 0.0, 0.0))
        self.assertLess(max(abs(x) for x in r), 1e-9)
        r2 = dg.residual_after_shift(P, N, (0.0, 0.3, 0.0))
        self.assertGreater(max(abs(x) for x in r2), 0.25)

    def test_open_field_slides_in_plane(self):
        P, N = scene('open_field')
        r = dg.residual_after_shift(P, N, (0.8, -0.5, 0.0))
        self.assertLess(max(abs(x) for x in r), 1e-9)


class Handling(unittest.TestCase):
    def setUp(self):
        P, N = scene('corridor')
        self.H = dg.hessian6(P, N)

    def test_truncated_solve_zeroes_degenerate_direction(self):
        d_true = [0.0, 0.0, 0.0, 0.0, 0.10, 0.05]                    # quan sát được: dịch y, z
        b = [sum(self.H[i][j] * d_true[j] for j in range(6)) for i in range(6)]
        b[3] += 1e-4                                                  # "nhiễu" dọc hướng suy biến
        d = dg.truncated_solve(self.H, b, L, TAU)
        self.assertAlmostEqual(d[3], 0.0, 9)
        self.assertAlmostEqual(d[4], 0.10, 6)
        self.assertAlmostEqual(d[5], 0.05, 6)

    def test_covariance_inflated_along_degenerate_direction_only(self):
        S = dg.inflate_covariance(self.H, 0.01 ** 2, L, TAU, 100.0)
        self.assertGreater(S[3][3], 50.0)                              # dọc hành lang: bất định lớn (m²)
        self.assertLess(S[4][4], 0.01)                                 # ngang: bất định nhỏ
        for i in range(6):
            for j in range(6):
                self.assertAlmostEqual(S[i][j], S[j][i], 9)


if __name__ == '__main__':
    unittest.main()

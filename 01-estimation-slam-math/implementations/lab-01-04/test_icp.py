"""Đặc tả nghiệm thu LAB-01-04. Bạn viết icp.py trong cùng thư mục; chạy: python3 test_icp.py -v"""
import math
import unittest

import icp
import sim_scans as sc

T_TRUE = (0.15, 0.30, -0.20)


class Kabsch(unittest.TestCase):
    def test_exact_correspondences(self):
        P = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (2.0, 1.5)]
        T = (math.radians(90), 2.0, 1.0)
        Q = icp.apply(T, P)
        got = icp.kabsch2d(P, Q)
        self.assertAlmostEqual(got[0], T[0], 9)
        self.assertAlmostEqual(got[1], T[1], 9)
        self.assertAlmostEqual(got[2], T[2], 9)

    def test_lesson_exercise_1(self):
        # bài 1.7, câu 1 (phiên bản 2D): P = tam giác, Q = quay 90° rồi tịnh tiến (2, 1)
        P = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]
        Q = [(2.0, 1.0), (2.0, 2.0), (1.0, 1.0)]
        th, tx, ty = icp.kabsch2d(P, Q)
        self.assertAlmostEqual(th, math.pi / 2, 9)
        self.assertAlmostEqual(tx, 2.0, 9)
        self.assertAlmostEqual(ty, 1.0, 9)

    def test_noise_is_least_squares(self):
        P = [(float(i), float(i % 3)) for i in range(20)]
        Q = icp.apply((0.3, 1.0, -1.0), P)
        Q = [(x + (0.01 if i % 2 else -0.01), y) for i, (x, y) in enumerate(Q)]
        th, tx, ty = icp.kabsch2d(P, Q)
        self.assertAlmostEqual(th, 0.3, delta=0.01)


class Registration(unittest.TestCase):
    def setUp(self):
        self.src, self.dst = sc.make_pair(sc.L_ROOM, T_TRUE, n=250, noise=0.003, seed=3)
        self.normals = icp.estimate_normals(self.dst)

    def test_normals_are_unit_and_perpendicular_to_walls(self):
        for (x, y), n in zip(self.dst, self.normals):
            self.assertAlmostEqual(math.hypot(*n), 1.0, 9)
        # tường y = 0 (đoạn đầu): pháp tuyến ≈ (0, ±1)
        ns = [n for (x, y), n in zip(self.dst, self.normals) if abs(y) < 0.02 and 1.0 < x < 5.0]
        self.assertTrue(len(ns) > 5)
        self.assertTrue(all(abs(n[0]) < 0.2 for n in ns))

    def test_p2p_converges(self):
        T, hist = icp.icp_p2p(self.src, self.dst, iters=80)
        te, ae = sc.compose_error(T, T_TRUE)
        self.assertLess(te, 0.05)
        self.assertLess(ae, 0.02)
        self.assertLess(hist[-1], hist[0])
        self.assertTrue(all(b <= a + 1e-9 for a, b in zip(hist, hist[1:])))   # RMS không tăng (bài 1.7, mục 4.2)

    def test_p2l_better_and_faster(self):
        Tp, hp = icp.icp_p2p(self.src, self.dst, iters=80)
        Tl, hl = icp.icp_p2l(self.src, self.dst, self.normals, iters=40)
        e_p = sc.compose_error(Tp, T_TRUE)[0]
        e_l = sc.compose_error(Tl, T_TRUE)[0]
        self.assertLess(e_l, 0.03)
        self.assertLessEqual(e_l, e_p + 1e-3)
        self.assertLess(len(hl), len(hp))

    def test_outlier_rejection(self):
        src = list(self.src) + [(30.0, 30.0), (-25.0, 10.0), (12.0, -40.0)]
        T, _ = icp.icp_p2p(src, self.dst, iters=80, max_dist=1.0)
        self.assertLess(sc.compose_error(T, T_TRUE)[0], 0.08)

    def test_bad_init_can_fail_local_minimum(self):
        # khởi tạo xoay ~ 180°: ICP kẹt ở cực tiểu cục bộ (bài 1.7, mục 4.2): chỉ kiểm tra RMS còn lớn
        T, hist = icp.icp_p2p(self.src, self.dst, init=(math.pi, 0.0, 0.0), iters=80)
        self.assertGreater(sc.compose_error(T, T_TRUE)[0] + sc.compose_error(T, T_TRUE)[1], 0.2)


class Degeneracy(unittest.TestCase):
    def _scene(self):
        import random
        rng = random.Random(0)
        a = sc.sample_polyline(sc.CORRIDOR_A, 200, rng)
        b = sc.sample_polyline(sc.CORRIDOR_B, 200, rng)
        pts = a + b
        nrm = [(0.0, -1.0)] * len(a) + [(0.0, 1.0)] * len(b)
        return pts, nrm

    def test_hessian_eigs_room_vs_corridor(self):
        src, dst = sc.make_pair(sc.L_ROOM, T_TRUE, n=250, noise=0.0, seed=3)
        nr = icp.estimate_normals(dst)
        lam_room, _ = icp.hessian_eigs(dst, nr)
        self.assertGreater(lam_room[-1] / lam_room[0], 1e-3)       # đủ ràng buộc mọi hướng
        pts, nrm = self._scene()
        lam, vec = icp.hessian_eigs(pts, nrm)
        self.assertLess(lam[-1] / lam[0], 1e-9)                    # suy biến
        # vector riêng ứng với λ_min ≈ trượt dọc hành lang (thành phần tx lớn nhất; biến: θ, tx, ty)
        v = [vec[r][-1] for r in range(3)]
        self.assertGreater(abs(v[1]), 0.99)

    def test_corridor_translation_along_axis_not_observable(self):
        import random
        rng = random.Random(1)
        dst = sc.sample_polyline(sc.CORRIDOR_A, 200, rng, 0.002) + sc.sample_polyline(sc.CORRIDOR_B, 200, rng, 0.002)
        nrm = [(0.0, -1.0)] * 200 + [(0.0, 1.0)] * 200
        T_true = (0.0, 0.8, 0.05)                      # lệch 0.8 m DỌC hành lang
        src = icp.apply((0.0, -0.8, -0.05), dst)       # nghịch đảo của T_true
        # damping nhỏ giữ hệ giải được; hướng suy biến không bị kéo về nghiệm
        T, _ = icp.icp_p2l(src, dst, nrm, iters=20, damping=1e-6)
        self.assertAlmostEqual(T[2], 0.05, delta=0.02)      # ngang: quan sát được
        # dọc hành lang: không có thông tin → ước lượng đứng nguyên ở giá trị khởi tạo (0), KHÔNG về 0.8,
        # dù RMS vẫn nhỏ (bài 1.7, mục 4.6: suy biến không lộ ra qua residual)
        self.assertLess(abs(T[1]), 0.05)
        self.assertGreater(abs(T[1] - 0.8), 0.5)


if __name__ == "__main__":
    unittest.main()

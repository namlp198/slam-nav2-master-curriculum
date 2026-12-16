"""Đặc tả nghiệm thu LAB-01-07 ☆. Bạn viết preint.py trong cùng thư mục; chạy: python3 test_preint.py -v

API: preintegrate(imu, dt, bg, ba, sig_g=0, sig_a=0) → đối tượng có dR, dv, dp, T, J_R_bg, J_v_bg, J_v_ba,
J_p_bg, J_p_ba, cov (9×9, thứ tự δφ, δv, δp); predict(state_i, pre, g); integrate_direct(state_i, imu, dt, bg, ba, g);
correct_bias(pre, bg_new, ba_new) → (dR, dv, dp); residual(state_i, state_j, pre, g) → 9 số.
Trạng thái = (R 3×3, v[3], p[3]); R là list-of-lists.
"""
import math
import random
import unittest

import mini_linalg as la
import preint as pi
import sim_imu as sim

G = [0.0, 0.0, -9.81]
I3 = la.eye(3)


def rot_err(R1, R2):
    return math.sqrt(sum(x * x for x in la.so3_log(la.matmul(la.transpose(R1), R2))))


def vec_err(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def some_state():
    return la.so3_exp([0.3, -0.2, 0.5]), [0.4, -0.1, 0.2], [1.0, 2.0, 3.0]


class Analytic(unittest.TestCase):
    def test_rest_example_lesson_1_5(self):
        imu = [((0.0, 0.0, 0.0), (0.0, 0.0, 9.81))] * 200
        pre = pi.preintegrate(imu, 0.005, [0] * 3, [0] * 3)
        self.assertAlmostEqual(pre.T, 1.0, 9)
        self.assertLess(rot_err(pre.dR, I3), 1e-12)
        for a, b in zip(pre.dv, (0.0, 0.0, 9.81)):
            self.assertAlmostEqual(a, b, 9)
        for a, b in zip(pre.dp, (0.0, 0.0, 4.905)):
            self.assertAlmostEqual(a, b, 9)
        # nằm yên: trạng thái không đổi (trọng lực và lực riêng triệt tiêu)
        R, v, p = pi.predict((I3, [0.0] * 3, [1.0, 1.0, 1.0]), pre, G)
        self.assertLess(rot_err(R, I3), 1e-12)
        self.assertLess(vec_err(v, [0, 0, 0]), 1e-9)
        self.assertLess(vec_err(p, [1, 1, 1]), 1e-9)

    def test_rotation_about_z_example(self):
        imu = [((0.0, 0.0, 1.0), (0.0, 0.0, 9.81))] * 200      # ω = 1 rad/s trong 1 s
        pre = pi.preintegrate(imu, 0.005, [0] * 3, [0] * 3)
        self.assertLess(rot_err(pre.dR, la.so3_exp([0, 0, 1.0])), 1e-9)
        for a, b in zip(pre.dv, (0.0, 0.0, 9.81)):
            self.assertAlmostEqual(a, b, 9)


class VsDirect(unittest.TestCase):
    def setUp(self):
        self.bg, self.ba = [0.01, -0.02, 0.015], [0.05, -0.03, 0.02]
        self.imu = sim.make_imu(T=1.0, dt=0.005, bg=self.bg, ba=self.ba, sig_g=0.002, sig_a=0.02, seed=3)

    def test_matches_direct_integration_any_initial_state(self):
        pre = pi.preintegrate(self.imu, 0.005, self.bg, self.ba)
        for st in (some_state(), (I3, [0.0] * 3, [0.0] * 3), (la.so3_exp([1.0, 0.2, -2.0]), [3.0, -1.0, 0.5], [-5.0, 2.0, 1.0])):
            Rj, vj, pj = pi.predict(st, pre, G)
            Rd, vd, pd = pi.integrate_direct(st, self.imu, 0.005, self.bg, self.ba, G)
            self.assertLess(rot_err(Rj, Rd), 1e-9)
            self.assertLess(vec_err(vj, vd), 1e-9)
            self.assertLess(vec_err(pj, pd), 1e-9)

    def test_residual_zero_on_consistent_states(self):
        pre = pi.preintegrate(self.imu, 0.005, self.bg, self.ba)
        si = some_state()
        sj = pi.predict(si, pre, G)
        for r in pi.residual(si, sj, pre, G):
            self.assertAlmostEqual(r, 0.0, 9)
        sj2 = (sj[0], [sj[1][0] + 0.1, sj[1][1], sj[1][2]], sj[2])
        self.assertGreater(abs(pi.residual(si, sj2, pre, G)[3]) + abs(pi.residual(si, sj2, pre, G)[4]) + abs(pi.residual(si, sj2, pre, G)[5]), 0.05)


class BiasCorrection(unittest.TestCase):
    def setUp(self):
        self.bg, self.ba = [0.01, -0.02, 0.015], [0.05, -0.03, 0.02]
        self.imu = sim.make_imu(T=1.0, dt=0.005, bg=self.bg, ba=self.ba, seed=5)

    def test_jacobians_match_finite_difference(self):
        pre = pi.preintegrate(self.imu, 0.005, self.bg, self.ba)
        eps = 1e-6
        for which, (name_v, name_p, base) in enumerate((("J_v_bg", "J_p_bg", self.bg), ("J_v_ba", "J_p_ba", self.ba))):
            for c in range(3):
                up, dn = list(base), list(base)
                up[c] += eps
                dn[c] -= eps
                a = pi.preintegrate(self.imu, 0.005, up if which == 0 else self.bg, up if which == 1 else self.ba)
                b = pi.preintegrate(self.imu, 0.005, dn if which == 0 else self.bg, dn if which == 1 else self.ba)
                for r in range(3):
                    self.assertAlmostEqual(getattr(pre, name_v)[r][c], (a.dv[r] - b.dv[r]) / (2 * eps), delta=2e-5)
                    self.assertAlmostEqual(getattr(pre, name_p)[r][c], (a.dp[r] - b.dp[r]) / (2 * eps), delta=2e-5)
                if which == 0:   # ∂ΔR/∂b_g: Log(ΔR⁻¹ ΔR(b+ε)) / ε = J_R_bg e_c
                    d = la.so3_log(la.matmul(la.transpose(pre.dR), a.dR))
                    d2 = la.so3_log(la.matmul(la.transpose(pre.dR), b.dR))
                    for r in range(3):
                        self.assertAlmostEqual(pre.J_R_bg[r][c], (d[r] - d2[r]) / (2 * eps), delta=2e-5)

    def test_first_order_correction_beats_no_correction(self):
        pre = pi.preintegrate(self.imu, 0.005, self.bg, self.ba)
        bg2 = [self.bg[0] + 2e-3, self.bg[1] - 1e-3, self.bg[2] + 1.5e-3]
        ba2 = [self.ba[0] - 1e-2, self.ba[1] + 8e-3, self.ba[2] + 5e-3]
        ref = pi.preintegrate(self.imu, 0.005, bg2, ba2)              # tích phân lại (đối chứng)
        dR, dv, dp = pi.correct_bias(pre, bg2, ba2)
        self.assertLess(rot_err(dR, ref.dR), 1e-4)     # sai số còn lại là bậc hai theo δb
        self.assertLess(vec_err(dv, ref.dv), 1e-4)
        self.assertLess(vec_err(dp, ref.dp), 1e-4)
        # không hiệu chỉnh sẽ sai lớn hơn nhiều
        self.assertGreater(rot_err(pre.dR, ref.dR), 20 * rot_err(dR, ref.dR))
        self.assertGreater(vec_err(pre.dv, ref.dv), 20 * vec_err(dv, ref.dv))


class Covariance(unittest.TestCase):
    def test_monte_carlo_matches_propagated_covariance(self):
        sg, sa, dt = 0.003, 0.03, 0.005
        clean = sim.make_imu(T=0.5, dt=dt)
        bg, ba = [0.0] * 3, [0.0] * 3
        ref = pi.preintegrate(clean, dt, bg, ba, sg, sa)
        rng = random.Random(0)
        n = 500
        errs = []
        for _ in range(n):
            noisy = [(tuple(w[i] + rng.gauss(0, sg) for i in range(3)), tuple(a[i] + rng.gauss(0, sa) for i in range(3)))
                     for w, a in clean]
            p = pi.preintegrate(noisy, dt, bg, ba)
            dphi = la.so3_log(la.matmul(la.transpose(ref.dR), p.dR))
            errs.append(list(dphi) + [p.dv[i] - ref.dv[i] for i in range(3)] + [p.dp[i] - ref.dp[i] for i in range(3)])
        for k in range(9):
            emp = sum(e[k] ** 2 for e in errs) / n
            self.assertAlmostEqual(emp / ref.cov[k][k], 1.0, delta=0.25, msg=f"phương sai thành phần {k}")


if __name__ == "__main__":
    unittest.main()

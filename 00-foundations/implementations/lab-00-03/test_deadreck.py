import math, unittest
import deadreck as d

class T(unittest.TestCase):
    def test_worked_example_lesson_0_4(self):
        e = d.step_euler((0, 0, 0), 0.5, 0, 0.5, 1.0); m = d.step_midpoint((0, 0, 0), 0.5, 0, 0.5, 1.0); x = d.step_exact((0, 0, 0), 0.5, 0, 0.5, 1.0)
        self.assertAlmostEqual(x[0], math.sin(0.5), 6); self.assertAlmostEqual(x[1], 1 - math.cos(0.5), 6)
        self.assertAlmostEqual(e[0], 0.5, 9); self.assertAlmostEqual(e[1], 0.0, 9)
        self.assertLess(math.hypot(m[0] - x[0], m[1] - x[1]), 0.01)

    def test_exact_straight_line_limit(self):
        p = d.step_exact((0, 0, 0.3), 1.0, 0, 0.0, 2.0)
        self.assertAlmostEqual(p[0], 2 * math.cos(0.3), 9); self.assertAlmostEqual(p[1], 2 * math.sin(0.3), 9)

    def test_diffdrive_roundtrip_and_numbers(self):
        dd = d.DiffDrive(r=0.1, b=0.4)
        vx, vy, wz = dd.forward(5.0, 7.0)
        self.assertAlmostEqual(vx, 0.6); self.assertAlmostEqual(wz, 0.5)
        v = dd.forward(*dd.inverse(0.3, 0, -0.2)); self.assertAlmostEqual(v[0], 0.3); self.assertAlmostEqual(v[2], -0.2)

    def test_ackermann(self):
        a = d.Ackermann(L=0.6, delta_max=math.radians(30)); self.assertAlmostEqual(a.r_min, 1.039, 3)
        with self.assertRaises(ValueError): a.inverse(0.5, 0, 0.9)      # đòi R < R_min
        with self.assertRaises(ValueError): a.inverse(0.0, 0, 0.3)
        v = a.forward(*a.inverse(0.5, 0, 0.4)); self.assertAlmostEqual(v[2], 0.4)

    def test_mecanum_roundtrip(self):
        m = d.Mecanum(); v = m.forward(*m.inverse(0.4, -0.2, 0.3))
        for a, b in zip(v, (0.4, -0.2, 0.3)): self.assertAlmostEqual(a, b)

    def test_integrator_error_ordering(self):
        dd = d.DiffDrive(); errs = {}
        P, _ = d.simulate(dd, "circle", T=80, dt=0.1, integrator="exact")
        for n in ("euler", "midpoint", "exact"):
            _, Q = d.simulate(dd, "circle", T=80, dt=0.1, integrator=n); errs[n] = d.pose_error(P[-1], Q[-1])[0]
        self.assertGreater(errs["euler"], errs["midpoint"]); self.assertLess(errs["exact"], 1e-9)

    def test_systematic_error_grows_with_distance(self):
        dd = d.DiffDrive(); P, Q = d.simulate(dd, "circle", T=40, wheel_err=(1.0, 1.01))
        e1 = d.pose_error(P[len(P) // 2], Q[len(Q) // 2])[1]; e2 = d.pose_error(P[-1], Q[-1])[1]
        self.assertGreater(e2, e1)

    def test_covariance_matches_monte_carlo(self):
        dt, b, kr, kl = 0.1, 0.4, 0.001, 0.001
        cmds = [(0.5, 0.15)] * 100
        A, _ = d.analytic_cov(cmds, b, kr, kl, dt); M, _ = d.monte_carlo_cov(cmds, b, kr, kl, dt, n=3000)
        for i in range(3):
            self.assertLess(abs(A[i][i] - M[i][i]) / M[i][i], 0.15, f"diag {i}: {A[i][i]} vs {M[i][i]}")

unittest.main()

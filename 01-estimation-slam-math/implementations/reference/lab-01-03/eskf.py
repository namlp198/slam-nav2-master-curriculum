"""LAB-01-03 — lời giải tham khảo: EKF và ESKF 2D (IMU + đo vị trí) và NEES/NIS. Chỉ xem sau khi tự làm."""
import math

import mini_linalg as la

N = 6   # trạng thái [px, py, vx, vy, theta, bg]


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def propagate(x, wm, am, dt):
    px, py, vx, vy, th, bg = x
    c, s = math.cos(th), math.sin(th)
    ax, ay = c * am[0] - s * am[1], s * am[0] + c * am[1]
    return [px + vx * dt + 0.5 * ax * dt * dt, py + vy * dt + 0.5 * ay * dt * dt,
            vx + ax * dt, vy + ay * dt, wrap(th + (wm - bg) * dt), bg]


def _dR_am(th, am):
    """∂(R(θ) a)/∂θ = J R a  (J = [[0,-1],[1,0]])."""
    c, s = math.cos(th), math.sin(th)
    return -s * am[0] - c * am[1], c * am[0] - s * am[1]


def jacobian_F(x, wm, am, dt):
    """EKF: F = ∂f/∂x của propagate."""
    gx, gy = _dR_am(x[4], am)
    F = la.eye(N)
    F[0][2] = F[1][3] = dt
    F[0][4], F[1][4] = 0.5 * gx * dt * dt, 0.5 * gy * dt * dt
    F[2][4], F[3][4] = gx * dt, gy * dt
    F[4][5] = -dt
    return F


def input_matrix(th, dt):
    """Gd: tác động của (n_a(2), n_g, n_bg) lên sai số trạng thái trong một bước."""
    c, s = math.cos(th), math.sin(th)
    G = la.zeros(N, 4)
    G[0][0], G[0][1] = 0.5 * dt * dt * c, -0.5 * dt * dt * s
    G[1][0], G[1][1] = 0.5 * dt * dt * s, 0.5 * dt * dt * c
    G[2][0], G[2][1] = dt * c, -dt * s
    G[3][0], G[3][1] = dt * s, dt * c
    # sai số hướng nhận nhiễu gyro; bias nhận bước ngẫu nhiên
    G[4][2] = dt
    G[5][3] = 1.0
    return G


class _Base:
    def __init__(self, x0, P0_diag, sig_g, sig_a, sig_bg, q_scale=1.0):
        self.x = list(x0)
        self.P = [[P0_diag[i] if i == j else 0.0 for j in range(N)] for i in range(N)]
        s = q_scale
        self.Qn = [[(sig_a * s) ** 2, 0, 0, 0], [0, (sig_a * s) ** 2, 0, 0],
                   [0, 0, (sig_g * s) ** 2, 0], [0, 0, 0, (sig_bg * s) ** 2]]

    def _Q(self, th, dt):
        G = input_matrix(th, dt)
        return la.matmul(la.matmul(G, self.Qn), la.transpose(G))

    def update_pos(self, z, sig_z):
        """Cập nhật đo vị trí; trả (innovation, S) để tính NIS."""
        H = [[1.0 if j == i else 0.0 for j in range(N)] for i in range(2)]
        nu = [z[0] - self.x[0], z[1] - self.x[1]]
        R = [[sig_z ** 2, 0.0], [0.0, sig_z ** 2]]
        Ht = la.transpose(H)
        S = la.add(la.matmul(la.matmul(H, self.P), Ht), R)
        K = la.matmul(la.matmul(self.P, Ht), la.inv(S))
        d = la.matvec(K, nu)
        self._inject(d)
        IKH = la.sub(la.eye(N), la.matmul(K, H))
        self.P = la.sym(la.add(la.matmul(la.matmul(IKH, self.P), la.transpose(IKH)),
                               la.matmul(la.matmul(K, R), la.transpose(K))))   # dạng Joseph
        return nu, S


class EKF(_Base):
    def predict(self, wm, am, dt):
        F = jacobian_F(self.x, wm, am, dt)
        Q = self._Q(self.x[4], dt)
        self.P = la.sym(la.add(la.matmul(la.matmul(F, self.P), la.transpose(F)), Q))
        self.x = propagate(self.x, wm, am, dt)

    def _inject(self, d):
        for i in range(N):
            self.x[i] += d[i]
        self.x[4] = wrap(self.x[4])


class ESKF(_Base):
    """Trạng thái sai số δ = [δp, δv, δθ, δbg]; F = exp(F_c dt) bậc 2; sau cập nhật: inject rồi reset (G = I trong 2D)."""

    def predict(self, wm, am, dt):
        gx, gy = _dR_am(self.x[4], am)
        Fc = la.zeros(N)
        Fc[0][2] = Fc[1][3] = 1.0
        Fc[2][4], Fc[3][4] = gx, gy
        Fc[4][5] = -1.0
        Fdt = la.scale(Fc, dt)
        F = la.add(la.add(la.eye(N), Fdt), la.scale(la.matmul(Fdt, Fdt), 0.5))
        Q = self._Q(self.x[4], dt)
        self.P = la.sym(la.add(la.matmul(la.matmul(F, self.P), la.transpose(F)), Q))
        self.x = propagate(self.x, wm, am, dt)

    def _inject(self, d):
        for i in range(N):
            self.x[i] += d[i]
        self.x[4] = wrap(self.x[4])
        # reset: δ ← 0, P ← G P Gᵀ với G = I (δθ cộng trực tiếp trong 2D)


def nees(e, P):
    return sum(ei * xi for ei, xi in zip(e, la.solve(P, e)))


def nis(nu, S):
    return sum(ni * xi for ni, xi in zip(nu, la.solve(S, nu)))


def run(filt_cls, sim, q_scale=1.0):
    """Chạy bộ lọc trên một lần mô phỏng; trả (danh sách NEES theo bước, danh sách NIS)."""
    p = sim["params"]
    f = filt_cls(sim["x0_est"], sim["P0"], p["sig_g"], p["sig_a"], p["sig_bg"], q_scale)
    out_nees, out_nis = [], []
    import sim_imu_pos as sm
    out_nees.append(nees(sm.error(sim["truth"][0], f.x), f.P))
    for k, (wm, am) in enumerate(sim["imu"]):
        f.predict(wm, am, p["dt"])
        if sim["pos"][k + 1] is not None:
            nu, S = f.update_pos(sim["pos"][k + 1], p["sig_z"])
            out_nis.append(nis(nu, S))
        out_nees.append(nees(sm.error(sim["truth"][k + 1], f.x), f.P))
    return out_nees, out_nis, f

"""LAB-00-03: dead reckoning cho P-DD / P-SS / P-AK / P-OM. Chỉ dùng thư viện chuẩn."""
import math, random

def wrap(a): return math.atan2(math.sin(a), math.cos(a))

# ---- Bộ tích phân tư thế (x, y, th) với vận tốc thân (vx, vy, wz) trong dt -------------------
def step_euler(p, vx, vy, wz, dt):
    x, y, th = p
    return (x + (vx * math.cos(th) - vy * math.sin(th)) * dt,
            y + (vx * math.sin(th) + vy * math.cos(th)) * dt, wrap(th + wz * dt))

def step_midpoint(p, vx, vy, wz, dt):
    x, y, th = p; thm = th + wz * dt / 2
    return (x + (vx * math.cos(thm) - vy * math.sin(thm)) * dt,
            y + (vx * math.sin(thm) + vy * math.cos(thm)) * dt, wrap(th + wz * dt))

def step_exact(p, vx, vy, wz, dt):
    """Cung tròn chính xác = Exp trên SE(2); khai triển Taylor khi |wz| rất nhỏ."""
    x, y, th = p; w = wz * dt
    if abs(w) < 1e-9: a, b = dt, 0.0                       # sin(w)/wz ~ dt, (1-cos w)/wz ~ 0
    else: a, b = math.sin(w) / wz, (1 - math.cos(w)) / wz
    dx, dy = vx * a - vy * b, vx * b + vy * a              # tịnh tiến trong frame đầu bước
    return (x + dx * math.cos(th) - dy * math.sin(th),
            y + dx * math.sin(th) + dy * math.cos(th), wrap(th + w))

INTEGRATORS = {"euler": step_euler, "midpoint": step_midpoint, "exact": step_exact}

# ---- Mô hình: từ đo lường cơ cấu -> vận tốc thân ------------------------------------------------
class DiffDrive:
    """Bánh vi sai; chi = 1 là lý tưởng, chi > 1 cho skid-steer (track hiệu dụng = chi * b)."""
    def __init__(self, r=0.1, b=0.4, chi=1.0): self.r, self.b, self.chi = r, b, chi
    def inverse(self, vx, vy, wz):                     # lệnh thân -> (wL, wR) rad/s
        be = self.b * self.chi
        return ((vx - wz * be / 2) / self.r, (vx + wz * be / 2) / self.r)
    def forward(self, wl, wr, **_):                    # (wL, wR) -> (vx, vy, wz)
        vl, vr = wl * self.r, wr * self.r
        return ((vl + vr) / 2, 0.0, (vr - vl) / (self.b * self.chi))

class Ackermann:
    """Bicycle, điểm tham chiếu ở trục sau. Đo lường = (v, delta)."""
    def __init__(self, L=0.6, delta_max=math.radians(30)): self.L, self.dmax = L, delta_max
    @property
    def r_min(self): return self.L / math.tan(self.dmax)
    def inverse(self, vx, vy, wz):
        if abs(vx) < 1e-6: raise ValueError("Ackermann không quay tại chỗ (vx ~ 0)")
        d = math.atan(self.L * wz / vx)
        if abs(d) > self.dmax + 1e-12: raise ValueError(f"vượt delta_max: delta={math.degrees(d):.1f} độ")
        return (vx, d)
    def forward(self, v, delta, **_): return (v, 0.0, v * math.tan(delta) / self.L)

class Mecanum:
    """4 bánh (FL, FR, RL, RR), con lăn chữ X. lxy = lx + ly."""
    def __init__(self, r=0.05, lxy=0.35): self.r, self.lxy = r, lxy
    def inverse(self, vx, vy, wz):
        k = self.lxy * wz
        return tuple((vx + s_y * vy + s_w * k) / self.r for s_y, s_w in ((-1, -1), (1, 1), (1, -1), (-1, 1)))
    def forward(self, w1, w2, w3, w4, **_):
        r = self.r
        return (r / 4 * (w1 + w2 + w3 + w4), r / 4 * (-w1 + w2 + w3 - w4),
                r / (4 * self.lxy) * (-w1 + w2 - w3 + w4))

# ---- Quỹ đạo tham chiếu: lệnh (vx, vy, wz) theo thời gian ------------------------------------
def command(profile, t):
    if profile == "circle":   return (0.5, 0.0, 0.25)                       # bán kính 2 m
    if profile == "square":                                                # cạnh 4 m, quay 90 độ tại chỗ nếu được
        T = 4.0 / 0.5 + (math.pi / 2) / 0.5; ph = t % T
        return (0.5, 0.0, 0.0) if ph < 8.0 else (0.0, 0.0, 0.5)
    if profile == "figure8":  return (0.5, 0.0, 0.4 * math.sin(2 * math.pi * t / 40))
    raise ValueError(profile)

def simulate(model, profile, T=80.0, dt=0.02, integrator="exact", wheel_err=(1.0, 1.0),
             noise=0.0, seed=0, truth_integrator="exact"):
    """Trả (đường thật, đường dead-reckoning).
    wheel_err = (kL, kR): hệ số sai số hệ thống nhân vào tốc độ từng bánh (ví dụ bán kính thực khác danh định).
    noise: độ lệch chuẩn tương đối của tốc độ mỗi bánh trong mỗi bước (sai số ngẫu nhiên)."""
    rng = random.Random(seed)
    truth = est = (0.0, 0.0, 0.0); P, Q = [truth], [est]
    step_t, step_e = INTEGRATORS[truth_integrator], INTEGRATORS[integrator]
    for k in range(int(T / dt)):
        cmd = command(profile, k * dt)
        # "thật": động học lý tưởng của lệnh
        truth = step_t(truth, *cmd, dt)
        # đo lường cơ cấu (với sai số) rồi tích phân bằng mô hình danh định
        u = model.inverse(*cmd)
        if isinstance(model, DiffDrive):
            wl = u[0] * wheel_err[0] * (1 + rng.gauss(0, noise)); wr = u[1] * wheel_err[1] * (1 + rng.gauss(0, noise))
            vel = model.forward(wl, wr)
        elif isinstance(model, Ackermann):
            vel = model.forward(u[0] * (1 + rng.gauss(0, noise)), u[1] + rng.gauss(0, noise * 0.1))
        else:
            vel = model.forward(*[w * (1 + rng.gauss(0, noise)) for w in u])
        est = step_e(est, *vel, dt)
        P.append(truth); Q.append(est)
    return P, Q

def pose_error(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1]), abs(wrap(a[2] - b[2]))

# ---- Covariance odometry vi sai: giải tích vs Monte Carlo -------------------------------------
def diff_cov_step(P, pose, dsr, dsl, b, kr, kl):
    x, y, th = pose; ds = (dsr + dsl) / 2; dth = (dsr - dsl) / b; tm = th + dth / 2
    c, s = math.cos(tm), math.sin(tm)
    Fx = [[1, 0, -ds * s], [0, 1, ds * c], [0, 0, 1]]
    Fd = [[c / 2 - ds / (2 * b) * s, c / 2 + ds / (2 * b) * s],
          [s / 2 + ds / (2 * b) * c, s / 2 - ds / (2 * b) * c], [1 / b, -1 / b]]
    S = [kr * abs(dsr), kl * abs(dsl)]
    new = [[sum(Fx[i][a] * P[a][bb] * Fx[j][bb] for a in range(3) for bb in range(3))
            + sum(Fd[i][a] * S[a] * Fd[j][a] for a in range(2)) for j in range(3)] for i in range(3)]
    return new, (x + ds * c, y + ds * s, wrap(th + dth))

def analytic_cov(path_cmds, b, kr, kl, dt):
    P = [[0.0] * 3 for _ in range(3)]; pose = (0.0, 0.0, 0.0)
    for vx, wz in path_cmds:
        dsr, dsl = (vx + wz * b / 2) * dt, (vx - wz * b / 2) * dt
        P, pose = diff_cov_step(P, pose, dsr, dsl, b, kr, kl)
    return P, pose

def monte_carlo_cov(path_cmds, b, kr, kl, dt, n=2000, seed=1):
    rng = random.Random(seed); ends = []
    for _ in range(n):
        pose = (0.0, 0.0, 0.0)
        for vx, wz in path_cmds:
            dsr, dsl = (vx + wz * b / 2) * dt, (vx - wz * b / 2) * dt
            dsr += rng.gauss(0, math.sqrt(kr * abs(dsr))); dsl += rng.gauss(0, math.sqrt(kl * abs(dsl)))
            pose = step_midpoint(pose, (dsr + dsl) / 2 / dt, 0.0, (dsr - dsl) / b / dt, dt)
        ends.append(pose)
    m = [sum(e[i] for e in ends) / n for i in range(3)]
    return [[sum((e[i] - m[i]) * (e[j] - m[j]) for e in ends) / (n - 1) for j in range(3)] for i in range(3)], m

if __name__ == "__main__":
    dd = DiffDrive()
    for name in ("euler", "midpoint", "exact"):
        _, q = simulate(dd, "circle", T=80, dt=0.1, integrator=name)
        print(f"{name:9s} dt=0.1: end=({q[-1][0]:.3f}, {q[-1][1]:.3f}, {q[-1][2]:.3f})")

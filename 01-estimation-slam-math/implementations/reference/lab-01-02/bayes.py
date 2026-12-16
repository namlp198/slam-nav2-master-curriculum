"""LAB-01-02 — lời giải tham khảo: lọc histogram, Kalman 1D, particle filter. Chỉ xem sau khi tự làm."""
import math


# ---------- lọc histogram (hành lang vòng tròn) ----------
def hist_correct(bel, world, z, p_hit, p_miss):
    out = [b * (p_hit if world[i] == z else p_miss) for i, b in enumerate(bel)]
    s = sum(out)
    return [v / s for v in out]


def hist_predict(bel, shift, p_exact, p_under, p_over):
    n = len(bel)
    out = [0.0] * n
    for i, b in enumerate(bel):
        out[(i + shift) % n] += p_exact * b
        out[(i + shift - 1) % n] += p_under * b
        out[(i + shift + 1) % n] += p_over * b
    return out


# ---------- Kalman 1D ----------
def kf_step(x, P, u, z, F, Q, H, R):
    xp = F * x + u
    Pp = F * P * F + Q
    S = H * Pp * H + R
    K = Pp * H / S
    xn = xp + K * (z - H * xp)
    Pn = (1 - K * H) * Pp          # 1D: dạng Joseph trùng với dạng đơn giản khi K tối ưu
    return xn, Pn, K


# ---------- resampling ----------
def ess(w):
    return 1.0 / sum(x * x for x in w)


def systematic_resample(w, u):
    """u ∈ [0, 1/N). Trả N chỉ số."""
    n = len(w)
    idx = []
    cdf = w[0]
    i = 0
    for j in range(n):
        pos = u + j / n
        while pos > cdf and i < n - 1:
            i += 1
            cdf += w[i]
        idx.append(i)
    return idx


# ---------- particle filter 2D (range tới landmark) ----------
class ParticleFilter:
    def __init__(self, landmarks, n, rng, sigma_r, noise_v, noise_w, init_box):
        self.lm, self.n, self.rng = landmarks, n, rng
        self.sigma_r, self.nv, self.nw = sigma_r, noise_v, noise_w
        x0, x1, y0, y1 = init_box
        self.p = [[rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(-math.pi, math.pi)] for _ in range(n)]
        self.w = [1.0 / n] * n

    def predict(self, v, w, dt):
        for s in self.p:
            vn = v + self.rng.gauss(0, self.nv)
            wn = w + self.rng.gauss(0, self.nw)
            s[2] += wn * dt
            s[0] += vn * math.cos(s[2]) * dt
            s[1] += vn * math.sin(s[2]) * dt

    def update(self, ranges):
        s2 = 2 * self.sigma_r ** 2
        logw = []
        for s, w in zip(self.p, self.w):
            ll = 0.0
            for (lx, ly), z in zip(self.lm, ranges):
                d = math.hypot(s[0] - lx, s[1] - ly) - z
                ll -= d * d / s2
            logw.append(math.log(max(w, 1e-300)) + ll)
        m = max(logw)                                   # trừ max để tránh underflow
        w = [math.exp(l - m) for l in logw]
        tot = sum(w)
        self.w = [x / tot for x in w]
        if self.neff() < self.n / 2:
            self._resample()

    def neff(self):
        return ess(self.w)

    def _resample(self):
        idx = systematic_resample(self.w, self.rng.random() / self.n)
        self.p = [list(self.p[i]) for i in idx]
        # chút nhiễu để chống suy biến mẫu (roughening)
        for s in self.p:
            s[0] += self.rng.gauss(0, 0.02)
            s[1] += self.rng.gauss(0, 0.02)
        self.w = [1.0 / self.n] * self.n

    def estimate(self):
        x = sum(w * s[0] for w, s in zip(self.w, self.p))
        y = sum(w * s[1] for w, s in zip(self.w, self.p))
        c = sum(w * math.cos(s[2]) for w, s in zip(self.w, self.p))
        sn = sum(w * math.sin(s[2]) for w, s in zip(self.w, self.p))
        return x, y, math.atan2(sn, c)

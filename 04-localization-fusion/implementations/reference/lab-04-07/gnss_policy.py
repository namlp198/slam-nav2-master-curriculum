"""LAB-04-07 — tham khảo: máy trạng thái chất lượng GNSS G0–G3, ngân sách trôi, giám sát quãng đi không có GNSS."""
G0, G1, G2, G3 = "G0", "G1", "G2", "G3"
ORDER = {G0: 0, G1: 1, G2: 2, G3: 3}

DEFAULT = dict(g0_sigma=0.05, g1_sigma=0.5, corr_age_g0=5.0, corr_age_g2=30.0, loss_timeout=10.0, hold_up=5.0)


def classify(fix_type, sigma, corr_age, th=DEFAULT):
    """Trạng thái tức thời (chưa có độ trễ nâng cấp)."""
    if fix_type == "none" or sigma is None:
        return G3
    if fix_type == "rtk_fixed" and sigma < th["g0_sigma"] and corr_age < th["corr_age_g0"]:
        return G0
    if fix_type in ("rtk_fixed", "rtk_float") and sigma < th["g1_sigma"] and corr_age < th["corr_age_g2"]:
        return G1
    return G2


class GnssPolicy:
    def __init__(self, th=None):
        self.th = dict(DEFAULT, **(th or {}))
        self.state = G3
        self.t_better = None            # thời điểm bắt đầu điều kiện tốt hơn trạng thái hiện tại
        self.t_last_good = None         # lần cuối nhận phép đo dùng được (không bị loại)
        self.log = []

    def update(self, t, fix_type, sigma, corr_age, gated_out=False):
        raw = classify(fix_type, sigma, corr_age, self.th)
        if not gated_out and raw != G3:
            self.t_last_good = t
        if gated_out or raw == G3:
            lost_for = float("inf") if self.t_last_good is None else t - self.t_last_good
            if raw == G3 and fix_type == "none" or lost_for > self.th["loss_timeout"]:
                raw = G3
            elif gated_out:
                raw = max(raw, G2, key=lambda s: ORDER[s])
        cur = self.state
        if ORDER[raw] > ORDER[cur]:                      # xấu đi: áp dụng ngay
            self._to(t, raw)
        elif ORDER[raw] < ORDER[cur]:                    # tốt lên: phải giữ ổn định hold_up giây
            if self.t_better is None:
                self.t_better = t
            if t - self.t_better >= self.th["hold_up"]:
                self._to(t, raw)
        else:
            self.t_better = None
        return self.state

    def _to(self, t, s):
        self.log.append((t, self.state, s))
        self.state, self.t_better = s, None


def fusion_policy(state):
    """(hợp nhất GNSS?, hệ số nhân phương sai đo, hệ số tốc độ điều hướng)."""
    return {G0: (True, 1.0, 1.0), G1: (True, 4.0, 0.5), G2: (False, None, 0.25), G3: (False, None, 0.0)}[state]


def drift_budget(lateral_tol, sigma_fix, drift_percent, safety=1.5):
    """Quãng đường tối đa chỉ dùng ước lượng cục bộ: D = (dung sai − σ_fix cuối)/(γ · trôi %/100), γ ≥ 1.5."""
    margin = lateral_tol - sigma_fix
    return max(0.0, margin / (safety * drift_percent / 100.0))


def time_budget(distance_budget, speed):
    return distance_budget / speed


class DriftMonitor:
    """Cộng dồn quãng đường kể từ lần cuối GNSS dùng được; 'stop' khi vượt ngân sách (chừa lề `margin` ∈ (0,1])."""

    def __init__(self, budget, margin=0.9):
        self.budget, self.margin, self.dist = budget, margin, 0.0

    def step(self, ds, gnss_ok):
        if gnss_ok:
            self.dist = 0.0
        else:
            self.dist += ds
        return "stop" if self.dist >= self.margin * self.budget else "ok"

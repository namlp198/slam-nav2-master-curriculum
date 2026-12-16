"""LAB-05-06 — chính sách suy giảm GNSS ngoài trời và đánh giá đầu-cuối (lời giải tham khảo)."""


class DegradationPolicy:
    """Dùng GNSS chỉ khi RTK; đi mù thì giảm tốc ở 50 % ngân sách trôi và dừng ở `margin` ngân sách."""

    def __init__(self, tau, drift_pct, sigma_fix=0.05, margin=0.9, slow_at=0.5, slow_factor=0.5, float_factor=0.7,
                 safety=1.5):
        self.budget = max(0.0, (tau - sigma_fix) / (safety * drift_pct / 100.0))
        self.margin, self.slow_at = margin, slow_at
        self.slow_factor, self.float_factor = slow_factor, float_factor
        self.d = 0.0

    def step(self, fix_type, ds):
        if fix_type in ("rtk_fixed", "rtk_float"):
            self.d = 0.0
            return True, (1.0 if fix_type == "rtk_fixed" else self.float_factor)
        self.d += ds
        if self.d >= self.margin * self.budget:
            return False, 0.0
        if self.d >= self.slow_at * self.budget:
            return False, self.slow_factor
        return False, 1.0


def evaluate(log, tau, route_len, dt=0.5):
    max_e = max(r["e"] for r in log)
    out = sum(1 for r in log if r["e"] > tau)
    stopped = sum(1 for r in log if r["sf"] == 0.0) * dt
    # quãng đi liên tục không có GNSS được dùng
    cur = best = 0.0
    prev_s = 0.0
    for r in log:
        ds = r["s"] - prev_s
        prev_s = r["s"]
        if r["use"] and r["fix"] != "none":
            cur = 0.0
        else:
            cur += ds
            best = max(best, cur)
    return dict(max_e=max_e, frac_out=out / len(log), stopped_time=stopped,
                completed=log[-1]["s"] >= route_len - 1e-9, max_no_gnss_dist=best)

"""LAB-04-08 — tham khảo: giám sát sức khỏe định vị, trả trạng thái theo mức của diagnostic_msgs (OK=0, WARN=1, ERROR=2, STALE=3)."""
OK, WARN, ERROR, STALE = 0, 1, 2, 3
NAMES = {OK: "OK", WARN: "WARN", ERROR: "ERROR", STALE: "STALE"}
DEFAULT = dict(cov_warn=0.25, cov_error=1.0, nis_warn_ratio=2.0, nis_error_ratio=4.0, nis_window=20, jump_error=0.5,
               age_warn=0.5, age_stale=2.0, debounce=3)


class HealthMonitor:
    def __init__(self, cfg=None):
        self.cfg = dict(DEFAULT, **(cfg or {}))
        self.nis = []
        self._streak = {}
        self._level = {}

    def _debounce(self, name, raw):
        """Mức xấu hơn phải kéo dài `debounce` lần mới được báo; tốt lên áp dụng ngay."""
        cur = self._level.get(name, OK)
        if raw <= cur:
            self._level[name] = raw
            self._streak[name] = 0
            return raw
        self._streak[name] = self._streak.get(name, 0) + 1
        if self._streak[name] >= self.cfg["debounce"]:
            self._level[name] = raw
            self._streak[name] = 0
            return raw
        return cur

    def update(self, cov_trace, nis=None, dof=2, jump=0.0, ages=None):
        """cov_trace: vết hiệp phương sai vị trí (m²). nis: bình phương Mahalanobis của innovation mới nhất (hoặc None).
        jump: bước nhảy lớn nhất gần đây của map→odom (m). ages: {tên nguồn: tuổi dữ liệu giây}.
        Trả dict {'level', 'name', 'checks': {tên: mức}, 'message'}."""
        c = self.cfg
        checks = {}
        raw = OK if cov_trace < c["cov_warn"] else WARN if cov_trace < c["cov_error"] else ERROR
        checks["covariance"] = self._debounce("covariance", raw)
        if nis is not None:
            self.nis.append(nis / dof)
            self.nis = self.nis[-c["nis_window"]:]
        if len(self.nis) >= c["nis_window"] // 2:
            m = sum(self.nis) / len(self.nis)
            raw = OK if m < c["nis_warn_ratio"] else WARN if m < c["nis_error_ratio"] else ERROR
        else:
            raw = OK
        checks["consistency"] = self._debounce("consistency", raw)
        checks["jump"] = self._debounce("jump", ERROR if jump > c["jump_error"] else OK)
        worst_age = max((ages or {}).values(), default=0.0)
        raw = OK if worst_age < c["age_warn"] else WARN if worst_age < c["age_stale"] else STALE
        checks["data_age"] = self._debounce("data_age", raw)
        level = max(checks.values())
        bad = [k for k, v in checks.items() if v == level and level > OK]
        return {"level": level, "name": NAMES[level], "checks": checks,
                "message": "OK" if level == OK else "%s: %s" % (NAMES[level], ", ".join(bad))}


def summary(level):
    """Trạng thái tóm tắt cho điều hướng."""
    return {OK: "HEALTHY", WARN: "DEGRADED", ERROR: "LOST", STALE: "LOST"}[level]

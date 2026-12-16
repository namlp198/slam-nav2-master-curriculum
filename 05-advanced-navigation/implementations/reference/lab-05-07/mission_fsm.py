"""LAB-05-07 — máy trạng thái nhiệm vụ lặp waypoint (lời giải tham khảo)."""
IDLE, NAVIGATING, PAUSED, RECOVERING = "IDLE", "NAVIGATING", "PAUSED", "RECOVERING"
RETURNING_HOME, COMPLETED, FAILED, CANCELED = "RETURNING_HOME", "COMPLETED", "FAILED", "CANCELED"
TERMINAL = (COMPLETED, FAILED, CANCELED)


class Mission:
    def __init__(self, waypoints, home, loops=1, max_retries=2, on_fail="abort", wp_timeout=120.0):
        self.waypoints = [tuple(w) for w in waypoints]
        self.home = tuple(home)
        self.loops, self.max_retries, self.on_fail, self.wp_timeout = loops, max_retries, on_fail, wp_timeout
        self.state = IDLE
        self.idx = 0
        self.loop = 0
        self.retries = 0
        self.t_goal = 0.0
        self.skipped = []
        self.at_home = False
        self.log = []

    # --- tiện ích ---
    def _send(self, goal, t):
        self.t_goal = t
        return ("send_goal", goal)

    def _fail_path(self, t):
        """Xử lý thất bại mục tiêu hiện tại theo chính sách."""
        if self.state == RETURNING_HOME:
            if self.retries < self.max_retries:
                self.retries += 1
                return [self._send(self.home, t)]
            self.state = FAILED
            return [("notify", "không về được home")]
        if self.retries < self.max_retries:
            self.retries += 1
            self.state = RECOVERING
            return [("recover",)]
        if self.on_fail == "skip":
            self.skipped.append(self.idx)
            acts = [("notify", f"bỏ qua waypoint {self.idx}")]
            return acts + self._advance(t)
        self.state = FAILED
        return [("notify", f"nhiệm vụ thất bại tại waypoint {self.idx}")]

    def _advance(self, t):
        self.retries = 0
        self.idx += 1
        if self.idx >= len(self.waypoints):
            self.loop += 1
            if self.loop >= self.loops:
                self.state = COMPLETED
                return [("notify", "hoàn thành nhiệm vụ")]
            self.idx = 0
        self.state = NAVIGATING
        return [self._send(self.waypoints[self.idx], t)]

    # --- xử lý sự kiện ---
    def handle(self, event, t=0.0):
        s = self.state
        if s in TERMINAL:
            self.log.append(("ignored", event, s))
            return []
        if event == "cancel":
            self.state = CANCELED
            return [("cancel_goal",), ("notify", "nhiệm vụ bị hủy")]
        if event == "start" and s == IDLE:
            self.state = NAVIGATING
            return [self._send(self.waypoints[self.idx], t)]
        if event == "pause" and s == NAVIGATING:
            self.state = PAUSED
            return [("cancel_goal",)]
        if event == "resume" and s == PAUSED:
            self.state = NAVIGATING
            return [self._send(self.waypoints[self.idx], t)]
        if event == "go_home" and s in (NAVIGATING, PAUSED, RECOVERING):
            self.state = RETURNING_HOME
            self.retries = 0
            return [("cancel_goal",), self._send(self.home, t)]
        if event == "goal_reached":
            if s == NAVIGATING:
                return self._advance(t)
            if s == RETURNING_HOME:
                self.state = COMPLETED
                self.at_home = True
                return [("notify", "đã về home")]
        if event == "goal_failed" and s in (NAVIGATING, RETURNING_HOME):
            return self._fail_path(t)
        if event == "recovery_done" and s == RECOVERING:
            self.state = NAVIGATING
            return [self._send(self.waypoints[self.idx], t)]
        if event == "tick" and s == NAVIGATING and t - self.t_goal > self.wp_timeout:
            return [("cancel_goal",)] + self._fail_path(t)
        if event != "tick":
            self.log.append(("ignored", event, s))
        return []

    # --- lưu / khôi phục ---
    def to_dict(self):
        return dict(waypoints=[list(w) for w in self.waypoints], home=list(self.home), loops=self.loops,
                    max_retries=self.max_retries, on_fail=self.on_fail, wp_timeout=self.wp_timeout,
                    state=self.state, idx=self.idx, loop=self.loop, retries=self.retries,
                    skipped=list(self.skipped), at_home=self.at_home)

    @classmethod
    def from_dict(cls, d):
        m = cls(d["waypoints"], d["home"], d["loops"], d["max_retries"], d["on_fail"], d["wp_timeout"])
        m.state, m.idx, m.loop, m.retries = d["state"], d["idx"], d["loop"], d["retries"]
        m.skipped, m.at_home = list(d["skipped"]), d["at_home"]
        return m

    def recover_after_restart(self, t=0.0):
        """Sau khởi động lại: gửi lại mục tiêu hiện tại (idempotent); PAUSED/IDLE/cuối giữ nguyên."""
        if self.state == NAVIGATING:
            return [self._send(self.waypoints[self.idx], t)]
        if self.state == RETURNING_HOME:
            return [self._send(self.home, t)]
        if self.state == RECOVERING:
            return [("recover",)]
        return []

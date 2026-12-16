"""LAB-03-06 — tham khảo: động cơ behavior tree tối giản theo ngữ nghĩa mô tả ở bài 3.6."""
from sim_nav import SUCCESS, FAILURE, RUNNING, IDLE


class Node:
    def __init__(self, children=()):
        self.children = list(children)
        self.status = IDLE

    def tick(self):
        self.status = self._tick()
        return self.status

    def _tick(self):
        raise NotImplementedError

    def _reset(self):
        pass

    def halt(self):
        for c in self.children:
            c.halt()
        self._reset()
        self.status = IDLE


class Sequence(Node):
    def __init__(self, children):
        super().__init__(children)
        self.idx = 0

    def _reset(self):
        self.idx = 0

    def _tick(self):
        while self.idx < len(self.children):
            s = self.children[self.idx].tick()
            if s == RUNNING:
                return RUNNING
            if s == FAILURE:
                self.halt()
                return FAILURE
            self.idx += 1
        self.idx = 0
        return SUCCESS


class ReactiveSequence(Node):
    def _tick(self):
        for i, c in enumerate(self.children):
            s = c.tick()
            if s == RUNNING:
                for later in self.children[i + 1:]:
                    later.halt()
                return RUNNING
            if s == FAILURE:
                self.halt()
                return FAILURE
        return SUCCESS


class PipelineSequence(Node):
    """Mỗi tick, tick mọi con theo thứ tự; con FAILURE → halt tất cả, FAILURE; kết quả = trạng thái con cuối."""

    def _tick(self):
        s = IDLE
        for c in self.children:
            s = c.tick()
            if s == FAILURE:
                self.halt()
                return FAILURE
        if s != RUNNING:
            self.halt()
        return s


class Fallback(Node):
    def __init__(self, children):
        super().__init__(children)
        self.idx = 0

    def _reset(self):
        self.idx = 0

    def _tick(self):
        while self.idx < len(self.children):
            s = self.children[self.idx].tick()
            if s == RUNNING:
                return RUNNING
            if s == SUCCESS:
                self.idx = 0
                return SUCCESS
            self.idx += 1
        self.idx = 0
        return FAILURE


class ReactiveFallback(Node):
    def _tick(self):
        for i, c in enumerate(self.children):
            s = c.tick()
            if s in (RUNNING, SUCCESS):
                for later in self.children[i + 1:]:
                    later.halt()
                return s
        return FAILURE


class RoundRobin(Node):
    def __init__(self, children):
        super().__init__(children)
        self.cur = 0

    def _reset(self):
        pass                       # giữ vị trí xoay vòng giữa các lần vào

    def _tick(self):
        n, failed = len(self.children), 0
        while failed < n:
            s = self.children[self.cur].tick()
            if s == RUNNING:
                return RUNNING
            self.cur = (self.cur + 1) % n
            if s == SUCCESS:
                return SUCCESS
            failed += 1
        return FAILURE


class RecoveryNode(Node):
    """children = [chính, phục hồi]. Chính chạy tối đa retries+1 lần, phục hồi tối đa retries lần."""

    def __init__(self, retries, children):
        super().__init__(children)
        self.retries, self.count, self.phase = retries, 0, 0

    def _reset(self):
        self.count, self.phase = 0, 0

    def _tick(self):
        main, rec = self.children
        while True:
            if self.phase == 0:
                s = main.tick()
                if s == SUCCESS:
                    self._reset()
                    return SUCCESS
                if s == RUNNING:
                    return RUNNING
                if self.count >= self.retries:
                    self._reset()
                    return FAILURE
                self.phase = 1
            s = rec.tick()
            if s == RUNNING:
                return RUNNING
            if s == FAILURE:
                self._reset()
                return FAILURE
            self.count += 1
            self.phase = 0


class RateController(Node):
    def __init__(self, period, clock, child):
        super().__init__([child])
        self.period, self.clock = period, clock
        self.first, self.start = True, 0.0

    def _reset(self):
        self.first = True

    def _tick(self):
        now = self.clock.now()
        child = self.children[0]
        if self.first or child.status == RUNNING or now - self.start >= self.period - 1e-9:
            self.first = False
            s = child.tick()
            if s == SUCCESS:
                self.start = now
            return s
        return self.status


class Inverter(Node):
    def _tick(self):
        s = self.children[0].tick()
        return {SUCCESS: FAILURE, FAILURE: SUCCESS}.get(s, s)


def build_default_tree(leaf, clock, retries=6, replan_period=1.0):
    """Cây điều hướng mặc định thu gọn (bài 3.6 mục 4.3). `leaf(name)` tạo nút lá."""
    plan = RateController(replan_period, clock, RecoveryNode(1, [leaf("compute_path"), leaf("clear_global")]))
    follow = RecoveryNode(1, [leaf("follow_path"), leaf("clear_local")])
    main = PipelineSequence([plan, follow])
    recovery = ReactiveFallback([
        leaf("goal_updated"),
        RoundRobin([Sequence([leaf("clear_local"), leaf("clear_global")]), leaf("spin"), leaf("wait"), leaf("backup")]),
    ])
    return RecoveryNode(retries, [main, recovery])


def worst_case_time(retries, t_plan_max, t_ctrl_max, t_recovery_max):
    """(N+1)·(T_plan + T_ctrl) + N·T_recovery."""
    return (retries + 1) * (t_plan_max + t_ctrl_max) + retries * t_recovery_max

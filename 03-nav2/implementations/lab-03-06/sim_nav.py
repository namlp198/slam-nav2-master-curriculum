"""Hạ tầng cho LAB-03-06 (cho sẵn): lá giả lập có kịch bản, đồng hồ, thế giới ghi log, vòng chạy cây."""
SUCCESS, FAILURE, RUNNING, IDLE = "SUCCESS", "FAILURE", "RUNNING", "IDLE"


class Clock:
    def __init__(self):
        self.t = 0.0

    def now(self):
        return self.t


class Leaf:
    """Nút lá giả lập. Mỗi lần thực hiện (execution) kéo dài `duration` tick (RUNNING … rồi kết quả).
    Kết quả của lần thực hiện thứ k là outcomes[min(k, len-1)]. Bị halt giữa chừng thì lần đó bị bỏ, không tiêu kết quả."""

    def __init__(self, name, world, outcomes=(SUCCESS,), duration=1, log=True, counter=None):
        self.name, self.world, self.outcomes, self.duration, self.log = name, world, list(outcomes), duration, log
        self.counter = counter if counter is not None else [0]
        self.children = []
        self.running = False
        self.ticks = 0
        self.status = IDLE

    def tick(self):
        if not self.running:
            self.running, self.ticks = True, 0
            if self.log:
                self.world.log.append(self.name)
        self.ticks += 1
        if self.ticks < self.duration:
            self.status = RUNNING
            return RUNNING
        self.running = False
        self.status = self.outcomes[min(self.counter[0], len(self.outcomes) - 1)]
        self.counter[0] += 1
        return self.status

    def halt(self):
        if self.running:
            self.running = False
            self.world.log.append("halt:" + self.name)
        self.status = IDLE


class World:
    """Giữ log, đồng hồ và cấu hình kết quả theo tên lá. Dùng `world.leaf(name)` làm nhà máy tạo lá cho cây."""

    def __init__(self, outcomes=None, durations=None, dt=0.1, silent=("goal_updated",)):
        self.log, self.clock, self.dt = [], Clock(), dt
        self.outcomes, self.durations, self.silent = dict(outcomes or {}), durations or {}, set(silent)
        self.outcomes.setdefault("goal_updated", (FAILURE,))      # mặc định: không có goal mới
        self._shared = {}

    def leaf(self, name):
        # các lá cùng tên dùng chung bộ đếm lần thực hiện (như cùng một server)
        counter = self._shared.setdefault(name, [0])
        return Leaf(name, self, self.outcomes.get(name, (SUCCESS,)), self.durations.get(name, 1),
                    name not in self.silent, counter)


def run(tree, world, max_ticks=500):
    """Tick cây đến khi không còn RUNNING hoặc hết max_ticks. Trả (status, số tick). Đồng hồ = k·dt."""
    status = RUNNING
    k = 0
    while k < max_ticks:
        world.clock.t = k * world.dt
        status = tree.tick()
        k += 1
        if status != RUNNING:
            break
    return status, k


def actions(world):
    """Log đã lọc: bỏ các dòng halt."""
    return [x for x in world.log if not x.startswith("halt:")]

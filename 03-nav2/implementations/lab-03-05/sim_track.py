"""Mô phỏng bám đường cho LAB-03-05 (cho sẵn): robot unicycle, lệnh bị trễ `delay` giây.
Đường = danh sách điểm [(x, y)]. controller(pose, path) -> (v, w); pose = (x, y, yaw)."""
import math
from collections import deque


def straight_path(length=30.0, step=0.1, y=0.0):
    n = int(length / step)
    return [(i * step, y) for i in range(n + 1)]


def arc_path(radius=2.0, angle=math.pi, step=0.05):
    """Cung tròn tâm (0, radius) bắt đầu tại gốc, đi ngược chiều kim đồng hồ."""
    n = int(radius * angle / step)
    return [(radius * math.sin(i * step / radius), radius * (1 - math.cos(i * step / radius))) for i in range(n + 1)]


def simulate(path, controller, start=(0.0, 0.5, 0.0), dt=0.05, T=40.0, delay=0.0, goal_tol=0.2, w_max=2.0):
    """Trả về danh sách (t, x, y, yaw, v_cmd, w_cmd). Dừng khi tới cuối đường hoặc hết T."""
    x, y, yaw = start
    q = deque([(0.0, 0.0)] * int(round(delay / dt)))
    out = []
    t = 0.0
    gx, gy = path[-1]
    while t < T:
        v, w = controller((x, y, yaw), path)
        w = max(-w_max, min(w_max, w))
        q.append((v, w))
        va, wa = q.popleft()
        x += va * math.cos(yaw) * dt
        y += va * math.sin(yaw) * dt
        yaw += wa * dt
        t += dt
        out.append((t, x, y, yaw, v, w))
        if math.hypot(gx - x, gy - y) < goal_tol:
            break
    return out

"""Mô phỏng phanh 1D cho LAB-03-07 (cho sẵn). Robot chạy dọc +x với vận tốc v0 về phía một bức tường điểm
tại x = wall_x. Cảm biến thấy tường với độ trễ tau_sense; lệnh dừng có hiệu lực sau tau_act rồi giảm tốc `decel`.
monitor.process(cmd, sources, now) được gọi ở mỗi bước (chu kỳ dt)."""
import math


def simulate_brake(monitor, v0, wall_x=10.0, tau_sense=0.1, tau_act=0.1, decel=1.0, front=0.35, dt=0.005, T=60.0):
    """Trả dict {'gap': khoảng cách còn lại giữa mũi robot và tường khi dừng (âm = đã đâm), 'collided': bool,
    'stop_time': thời điểm dừng, 'trigger_time': lúc monitor lần đầu cắt lệnh}."""
    wall = [(wall_x, y / 20.0) for y in range(-10, 11)]
    pos, v = 0.0, v0
    hist = []                                  # lịch sử vị trí để cảm biến "thấy" trễ
    cmd_hist = []
    t = 0.0
    trigger = None
    collided = False
    while t < T:
        hist.append(pos)
        k_old = max(0, len(hist) - 1 - int(round(tau_sense / dt)))
        p_old = hist[k_old]
        pts = [(wx - p_old, wy) for wx, wy in wall]               # điểm trong khung base_link lúc đo
        out, _ = monitor.process((v0, 0.0, 0.0), {"scan": (t, pts)}, t)
        if trigger is None and out[0] < v0 - 1e-9:
            trigger = t
        cmd_hist.append(out[0])
        k_cmd = max(0, len(cmd_hist) - 1 - int(round(tau_act / dt)))
        target = cmd_hist[k_cmd]
        if target < v:
            v = max(target, v - decel * dt)
        else:
            v = min(target, v + 5.0 * dt)
        pos += v * dt
        t += dt
        if pos + front >= wall_x:
            collided = True
        if v < 1e-6 and t > 0.5 and target < 1e-9:
            break
    return {"gap": wall_x - (pos + front), "collided": collided, "stop_time": t, "trigger_time": trigger}

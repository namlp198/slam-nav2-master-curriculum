"""Mô phỏng tiếp cận chướng ngại 1D có độ trễ lệnh và phanh giới hạn (CHO SẴN, không sửa)."""
import math


def simulate_approach(limit_fn, v_des=1.5, a_brake=1.0, latency=0.2, detect_range=6.0,
                      obstacle_x=20.0, obstacle_v=0.0, robot_r=0.3, obstacle_r=0.2,
                      dt=0.01, T=60.0):
    """Robot chạy theo +x. limit_fn(gap, latency, a_brake) -> tốc độ tối đa cho phép.
    Chỉ thấy chướng ngại khi gap <= detect_range. Lệnh có trễ `latency`.
    Trả dict: collided, min_gap, t, v_impact."""
    x = v = t = 0.0
    ox = obstacle_x
    active = v_des
    pending = []
    min_gap = math.inf
    while t < T:
        gap = ox - x - robot_r - obstacle_r
        min_gap = min(min_gap, gap)
        if gap <= 0:
            return {"collided": True, "min_gap": gap, "t": t, "v_impact": v}
        vc = min(v_des, limit_fn(gap, latency, a_brake)) if gap <= detect_range else v_des
        pending.append((t + latency, vc))
        while pending and pending[0][0] <= t:
            active = pending.pop(0)[1]
        if v < active:
            v = min(active, v + 1.0 * dt)
        else:
            v = max(active, v - a_brake * dt)
        x += v * dt
        ox += obstacle_v * dt
        t += dt
        if v < 1e-9 and active == 0.0 and all(p[1] == 0.0 for p in pending):
            break
    return {"collided": False, "min_gap": min_gap, "t": t, "v_impact": 0.0}

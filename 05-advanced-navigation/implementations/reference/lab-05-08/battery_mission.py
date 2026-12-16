"""LAB-05-08 ☆ — nhiệm vụ nhận biết pin, quay về đế sạc (lời giải tham khảo)."""
import math


def power(v, p0, k):
    """Công suất tiêu thụ (W) ở tốc độ v: nền + thành phần ~ v³."""
    return p0 + k * v ** 3


def energy_per_m(v, p0, k):
    """Năng lượng trên mét (Wh/m)."""
    return power(v, p0, k) / v / 3600.0


def optimal_speed(p0, k):
    """Tốc độ tối thiểu hóa năng lượng/m: d/dv (p0/v + k v²) = 0."""
    return (p0 / (2 * k)) ** (1.0 / 3.0)


def soc_after(soc, dist, v, cap_wh, p0, k):
    return max(0.0, soc - dist * energy_per_m(v, p0, k) / cap_wh)


def _need(dist, v, cap_wh, p0, k):
    return dist * energy_per_m(v, p0, k) / cap_wh


def reserve_soc(dist_home, v, cap_wh, p0, k, soc_min=0.15, margin=0.2):
    """SOC tối thiểu cần có để còn về được home: soc_min + (1+margin)·năng lượng về."""
    return soc_min + (1.0 + margin) * _need(dist_home, v, cap_wh, p0, k)


def decide(soc, dist_remaining, dist_home, v, cap_wh, p0, k, soc_min=0.15, margin=0.2):
    reserve_now = reserve_soc(dist_home, v, cap_wh, p0, k, soc_min, margin)
    if soc < reserve_now:
        return "abort_low_battery"
    after_mission = soc - _need(dist_remaining, v, cap_wh, p0, k)
    # sau khi làm hết phần còn lại, vẫn phải còn đủ dự trữ để về home
    if after_mission < reserve_now:
        return "return_to_dock"
    return "continue"


def max_loops(soc, loop_dist, dist_home, v, cap_wh, p0, k, soc_min=0.15, margin=0.2):
    reserve = reserve_soc(dist_home, v, cap_wh, p0, k, soc_min, margin)
    per = _need(loop_dist, v, cap_wh, p0, k)
    n = 0
    while soc - (n + 1) * per >= reserve:
        n += 1
    return n


class ChargeController:
    def __init__(self, resume_soc=0.9):
        self.resume_soc = resume_soc

    def done(self, soc):
        return soc >= self.resume_soc


def approach_pose(dock, standoff=0.8):
    x, y, yaw = dock
    return x - standoff * math.cos(yaw), y - standoff * math.sin(yaw), yaw


def _wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def dock_alignment(pose, dock, tol_lat=0.03, tol_yaw=math.radians(3.0)):
    """Trả (ok, lat, lon, dyaw) trong khung đế: lon<0 = còn phía sau đế; lat>0 = lệch trái."""
    dx, dy = pose[0] - dock[0], pose[1] - dock[1]
    c, s = math.cos(dock[2]), math.sin(dock[2])
    lon = dx * c + dy * s
    lat = -dx * s + dy * c
    dyaw = _wrap(pose[2] - dock[2])
    return (abs(lat) <= tol_lat and abs(dyaw) <= tol_yaw), lat, lon, dyaw

"""LAB-03-09 — tham khảo: Motion Command Adapter (chuyển đổi động học, giới hạn, watchdog, máy trạng thái)."""
import math

INIT, READY, AUTO, MANUAL, FAULT, ESTOP = "INIT", "READY", "AUTO", "MANUAL", "FAULT", "ESTOP"


# ---------- chuyển đổi động học ----------
def ackermann(v, w, wheelbase, delta_max, v_eps=0.05):
    """(v, w) → (v_out, delta, cờ).  Cờ: 'ok' | 'saturated' | 'no_turn_at_rest'."""
    if abs(v) < v_eps:
        return v, 0.0, ("no_turn_at_rest" if abs(w) > 1e-3 else "ok")
    d = math.atan(wheelbase * w / v)
    if abs(d) > delta_max:
        return v, math.copysign(delta_max, d), "saturated"
    return v, d, "ok"


def diff_drive(v, w, track, wheel_max, chi=1.0):
    """(v, w) → (v_trái, v_phải, hệ số co giãn). Co giãn cả hai bánh để giữ bán kính cong."""
    be = chi * track
    vl, vr = v - w * be / 2.0, v + w * be / 2.0
    m = max(abs(vl), abs(vr))
    s = 1.0 if m <= wheel_max else wheel_max / m
    return vl * s, vr * s, s


def mecanum(vx, vy, wz, r, lx, ly, wheel_max):
    """(vx, vy, wz) → tốc độ góc 4 bánh (FL, FR, RL, RR) [rad/s]; co giãn chung nếu vượt wheel_max."""
    k = lx + ly
    w = [(vx - vy - k * wz) / r, (vx + vy + k * wz) / r, (vx + vy - k * wz) / r, (vx - vy + k * wz) / r]
    m = max(abs(x) for x in w)
    s = 1.0 if m <= wheel_max else wheel_max / m
    return [x * s for x in w], s


def slew(prev, target, rate, dt):
    return prev + max(-rate * dt, min(rate * dt, target - prev))


def deadband_map(v, v_min, v_max):
    """Ánh xạ lại để lệnh nhỏ khác 0 vẫn vượt vùng chết: v_min + (v_max−v_min)·|v|/v_max; 0 → 0."""
    if v == 0:
        return 0.0
    return math.copysign(v_min + (v_max - v_min) * abs(v) / v_max, v)


def coast_distance(v, timeout, decel):
    """Quãng đi thêm khi mất lệnh: v·T + v²/(2d)."""
    return abs(v) * timeout + v * v / (2.0 * decel)


# ---------- adapter ----------
class Adapter:
    def __init__(self, v_max=1.0, v_min=-0.3, w_max=1.0, a_max=1.0, d_max=1.5, alpha_max=3.0, cmd_timeout=0.3,
                 max_invalid=3):
        self.v_max, self.v_min, self.w_max = v_max, v_min, w_max
        self.a_max, self.d_max, self.alpha_max = a_max, d_max, alpha_max
        self.cmd_timeout, self.max_invalid = cmd_timeout, max_invalid
        self.mode = INIT
        self.v = self.w = 0.0
        self.nav = None            # (t, v, w)
        self.man = None
        self.manual_active = False
        self.estop_active = False
        self.invalid = 0
        self.last_t = None
        self.flags = set()
        self.log = []

    # --- sự kiện ---
    def _to(self, mode, t, why):
        self.log.append((t, self.mode, mode, why))
        self.mode = mode

    def self_check_ok(self, t):
        if self.mode == INIT:
            self._to(READY, t, "self-check")

    def enable(self, t):
        if self.mode == READY:
            self._to(AUTO, t, "enable")
            return True
        return False

    def estop(self, t):
        self.estop_active = True
        if self.mode != ESTOP:
            self._to(ESTOP, t, "estop")
        self.v = self.w = 0.0

    def release_estop(self):
        self.estop_active = False

    def reset(self, t):
        """Thoát FAULT/ESTOP về READY, chỉ khi E-stop đã nhả."""
        if self.mode in (FAULT, ESTOP) and not self.estop_active:
            self.invalid = 0
            self.nav = self.man = None
            self._to(READY, t, "reset")
            return True
        return False

    def set_manual(self, t, active):
        if active and self.mode == AUTO:
            self.manual_active = True
            self._to(MANUAL, t, "override")
        elif not active and self.mode == MANUAL:
            self.manual_active = False
            self._to(AUTO, t, "release")

    @staticmethod
    def _valid(v, w):
        return math.isfinite(v) and math.isfinite(w)

    def on_nav_cmd(self, t, v, w):
        if not self._valid(v, w):
            self.invalid += 1
            self.flags.add("invalid")
            if self.invalid >= self.max_invalid and self.mode in (AUTO, MANUAL):
                self._to(FAULT, t, "invalid commands")
            return False
        self.invalid = 0
        self.nav = (t, v, w)
        return True

    def on_manual_cmd(self, t, v, w):
        if self._valid(v, w):
            self.man = (t, v, w)

    # --- bước điều khiển ---
    def step(self, t):
        """Gọi đều đặn. Trả (v_out, w_out)."""
        dt = 0.0 if self.last_t is None else max(0.0, t - self.last_t)
        self.last_t = t
        self.flags = {f for f in self.flags if f == "invalid"} if self.invalid else set()
        if self.mode in (INIT, READY, FAULT, ESTOP):
            self.v = self.w = 0.0
            return 0.0, 0.0
        src = self.man if self.mode == MANUAL else self.nav
        tv = tw = 0.0
        if src is not None and (t - src[0]) <= self.cmd_timeout:
            tv, tw = src[1], src[2]
        else:
            self.flags.add("timeout")
        lim_v = max(self.v_min, min(self.v_max, tv))
        lim_w = max(-self.w_max, min(self.w_max, tw))
        if lim_v != tv or lim_w != tw:
            self.flags.add("limited")
        # slew: tăng |v| theo a_max, giảm |v| theo d_max
        self.v = self._slew_lin(self.v, lim_v, dt)
        self.w = slew(self.w, lim_w, self.alpha_max, dt)
        return self.v, self.w

    def _slew_lin(self, prev, target, dt):
        rate = self.d_max if abs(target) < abs(prev) or target * prev < 0 else self.a_max
        return slew(prev, target, rate, dt)

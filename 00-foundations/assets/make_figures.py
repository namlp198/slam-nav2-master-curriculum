"""Sinh các hình minh họa M00 (SVG), chỉ dùng thư viện chuẩn. Chạy: python make_figures.py"""
import math
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
BLUE, ORANGE, GREEN, RED, PURPLE, GRAY, INK = (
    "#1f6feb", "#d9730d", "#1a7f37", "#cf222e", "#8250df", "#8c959f", "#1f2328")


class Svg:
    def __init__(self, w, h, title, sub):
        self.w, self.h = w, h
        self.e = [f'<rect width="{w}" height="{h}" fill="white"/>']
        self.text(24, 32, title, 20, bold=True)
        self.text(24, 54, sub, 13, GRAY)

    def text(self, x, y, s, size=13, color=INK, anchor="start", bold=False):
        weight = ' font-weight="bold"' if bold else ""
        self.e.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" '
                      f'text-anchor="{anchor}"{weight}>{escape(s)}</text>')

    def line(self, x1, y1, x2, y2, color=INK, width=1.5, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.e.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                      f'stroke="{color}" stroke-width="{width}"{d}/>')

    def arrow(self, x1, y1, x2, y2, color=INK, width=2, dash=None):
        a = math.atan2(y2 - y1, x2 - x1)
        head = 5 + 2 * width
        bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
        self.line(x1, y1, bx, by, color, width, dash)
        px, py = -math.sin(a) * head * 0.45, math.cos(a) * head * 0.45
        self.poly([(x2, y2), (bx + px, by + py), (bx - px, by - py)], fill=color, close=True)

    def poly(self, pts, color="none", width=1.5, fill="none", dash=None, close=False, opacity=1):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        tag = "polygon" if close else "polyline"
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.e.append(f'<{tag} points="{p}" stroke="{color}" stroke-width="{width}" '
                      f'fill="{fill}" fill-opacity="{opacity}"{d}/>')

    def circle(self, x, y, r, fill=INK, color="none", opacity=1):
        self.e.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" '
                      f'stroke="{color}" fill-opacity="{opacity}"/>')

    def box(self, x, y, w, h, color=INK, fill="white", rx=6, width=1.5):
        self.e.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
                      f'stroke="{color}" stroke-width="{width}" fill="{fill}"/>')

    def save(self, name):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" font-family="Segoe UI, Arial, sans-serif">')
        (OUT / name).write_text(head + "\n".join(self.e) + "</svg>\n", encoding="utf-8")


class Axes:
    """Hệ trục toán học (y hướng lên) đặt trong một khung pixel, tỉ lệ x/y riêng."""

    def __init__(self, s, x, y, w, h, xlim, ylim):
        self.s, self.x, self.y, self.w, self.h = s, x, y, w, h
        self.xlim, self.ylim = xlim, ylim

    def p(self, u, v):
        (a, b), (c, d) = self.xlim, self.ylim
        return (self.x + (u - a) / (b - a) * self.w, self.y + self.h - (v - c) / (d - c) * self.h)

    def frame(self, xticks, yticks, xlabel, ylabel, title, fmt="{:g}"):
        s = self.s
        s.box(self.x, self.y, self.w, self.h, GRAY, rx=0, width=1)
        for t in xticks:
            px, _ = self.p(t, self.ylim[0])
            s.line(px, self.y, px, self.y + self.h, "#eaeef2", 1)
            s.text(px, self.y + self.h + 16, fmt.format(t), 11, GRAY, "middle")
        for t in yticks:
            _, py = self.p(self.xlim[0], t)
            s.line(self.x, py, self.x + self.w, py, "#eaeef2", 1)
            s.text(self.x - 6, py + 4, fmt.format(t), 11, GRAY, "end")
        s.text(self.x + self.w / 2, self.y + self.h + 34, xlabel, 12, anchor="middle")
        s.text(self.x, self.y - 26, title, 14, bold=True)
        s.text(self.x, self.y - 9, ylabel, 12, GRAY)

    def curve(self, pts, color, width=2, **kw):
        self.s.poly([self.p(*q) for q in pts], color, width, **kw)


# ---------------------------------------------------------------- Hình 1
def fig_covariance():
    s = Svg(980, 540, "Hình 1. Covariance: ellipse bất định và lan truyền qua hàm phi tuyến",
            "Bài 0.1 §4.3 và bài 0.3 §4.2, §4.6")
    a = Axes(s, 60, 120, 340, 340, (-3, 3), (-3, 3))
    a.frame([-2, -1, 0, 1, 2], [-2, -1, 0, 1, 2], "x", "y", "Σ = [[4, 1], [1, 3]]")
    l1, l2 = (7 + 5 ** 0.5) / 2, (7 - 5 ** 0.5) / 2
    ang = math.atan2(l1 - 4, 1)
    c, sn = math.cos(ang), math.sin(ang)
    rnd = random.Random(1)
    l11 = 2.0
    l21, l22 = 0.5, (3 - 0.25) ** 0.5
    for _ in range(350):
        g1, g2 = rnd.gauss(0, 1), rnd.gauss(0, 1)
        u, v = l11 * g1 / 2, (l21 * g1 + l22 * g2) / 2  # mẫu của Σ/4 để nằm gọn trong khung
        if abs(u) < 3 and abs(v) < 3:
            s.circle(*a.p(u, v), 1.6, GRAY, opacity=0.6)
    pts = []
    for i in range(121):
        t = 2 * math.pi * i / 120
        p, q = l1 ** 0.5 * math.cos(t), l2 ** 0.5 * math.sin(t)
        pts.append((c * p - sn * q, sn * p + c * q))
    a.curve(pts, BLUE, 2.5)
    o = a.p(0, 0)
    for lam, vx, vy, col, name in ((l1, c, sn, RED, "√λ₁ v₁ = 2.15"), (l2, -sn, c, GREEN, "√λ₂ v₂ = 1.54")):
        end = a.p(vx * lam ** 0.5, vy * lam ** 0.5)
        s.arrow(*o, *end, col, 2.5)
        s.text(end[0] + (8 if vx > 0 else -8), end[1] - 14, name, 12, col, "start" if vx > 0 else "end", True)
    s.text(68, 450, "xanh: xᵀΣ⁻¹x = 1 · chấm: mẫu của N(0, Σ/4)", 11, GRAY)

    b = Axes(s, 530, 120, 400, 340, (5.5, 11.5), (1.5, 8.5))
    b.frame([6, 7, 8, 9, 10, 11], [2, 3, 4, 5, 6, 7, 8], "x (m)", "y (m)",
            "LiDAR: (r, θ) → (x, y), r = 10 m, θ = 30°")
    rnd = random.Random(2)
    for _ in range(700):
        r, th = rnd.gauss(10, 0.1), rnd.gauss(math.radians(30), math.radians(8))
        u, v = r * math.cos(th), r * math.sin(th)
        if 5.5 < u < 11.5 and 1.5 < v < 8.5:
            s.circle(*b.p(u, v), 1.6, ORANGE, opacity=0.6)
    th0, sr, st = math.radians(30), 0.1, math.radians(8)
    j = ((math.cos(th0), -10 * math.sin(th0)), (math.sin(th0), 10 * math.cos(th0)))
    pts = []
    for i in range(121):
        t = 2 * math.pi * i / 120
        dr, dt = 2 * sr * math.cos(t), 2 * st * math.sin(t)
        pts.append((10 * math.cos(th0) + j[0][0] * dr + j[0][1] * dt,
                    10 * math.sin(th0) + j[1][0] * dr + j[1][1] * dt))
    b.curve(pts, BLUE, 2.5)
    s.text(540, 424, "cam: mẫu Monte Carlo (σθ = 8°, phóng đại)", 12, ORANGE)
    s.text(540, 442, "xanh: ellipse 2σ từ J Σ Jᵀ (tuyến tính hóa)", 12, BLUE)
    s.text(490, 524, "Đám mẫu cong hình “quả chuối”, ellipse thẳng không ôm được: bất định góc lớn thì EKF dễ quá tự tin.", 13, anchor="middle")
    s.save("m00-01-covariance.svg")


# ---------------------------------------------------------------- Hình 2
def fig_bayes():
    s = Svg(980, 440, "Hình 2. Hợp nhất Bayes hai ước lượng Gauss",
            "Bài 0.3 §4.3: 1/σ² = 1/σ₁² + 1/σ₂²,  μ = σ² (μ₁/σ₁² + μ₂/σ₂²)")
    a = Axes(s, 70, 110, 860, 260, (8.5, 12), (0, 1.7))
    a.frame([8.5, 9, 9.5, 10, 10.5, 11, 11.5, 12], [0, 0.5, 1, 1.5], "vị trí x (m)", "mật độ p(x)", "")
    var = 1 / (1 / 0.25 + 1 / 0.09)
    mu = var * (10 / 0.25 + 10.6 / 0.09)
    for m, sd, col, name, lx, ly in (
            (10, 0.5, ORANGE, "Odometry (tiên nghiệm): μ=10.0, σ=0.5", 90, 160),
            (10.6, 0.3, GREEN, "GNSS (phép đo): μ=10.6, σ=0.3", 640, 180),
            (mu, var ** 0.5, BLUE, f"Hậu nghiệm: μ={mu:.2f}, σ={var ** 0.5:.3f}", 640, 140)):
        pts = []
        for i in range(351):
            x = 8.5 + i / 100
            pts.append((x, math.exp(-(x - m) ** 2 / (2 * sd * sd)) / (sd * (2 * math.pi) ** 0.5)))
        a.curve(pts, col, 3)
        top = a.p(m, 1 / (sd * (2 * math.pi) ** 0.5))
        s.line(top[0], top[1], top[0], a.p(m, 0)[1], col, 1.2, "4,4")
        s.text(lx, ly, name, 13, col, bold=True)
    s.text(490, 425, "Kết quả nghiêng về nguồn chính xác hơn và hẹp hơn (chắc hơn) cả hai nguồn.", 13, anchor="middle")
    s.save("m00-02-bayes.svg")


# ---------------------------------------------------------------- Hình 3
def triad(s, a, x, y, yaw, length, name, dx=6, dy=16):
    o = a.p(x, y)
    for ang, col, lab in ((yaw, RED, "x"), (yaw + math.pi / 2, GREEN, "y")):
        e = a.p(x + length * math.cos(ang), y + length * math.sin(ang))
        s.arrow(*o, *e, col, 2.5)
        s.text(e[0] + 4, e[1] - 4, lab, 12, col, bold=True)
    s.circle(*o, 4)
    s.text(o[0] + dx, o[1] + dy, name, 13, bold=True)


def fig_frames():
    s = Svg(980, 700, "Hình 3. Chuỗi biến đổi: lidar_link → base_link → map",
            "Bài 0.2 §4.2: ᵂp = ᵂT_B · ᴮT_S · ˢp (nhìn từ trên xuống; mỗi ô 1 m)")
    a = Axes(s, 70, 110, 500, 540, (-2, 8), (-1, 9.8))
    a.frame(range(-1, 8), range(0, 10), "x trong map (m)", "y trong map (m)", "")
    triad(s, a, 0, 0, 0, 1, "map")
    # base_link tại (2, 3), yaw 90°; lidar cách base 0.2 m về trước (+y của map)
    s.poly([a.p(*q) for q in ((1.6, 2.6), (2.4, 2.6), (2.4, 3.45), (1.6, 3.45))], GRAY, fill=GRAY, opacity=0.2, close=True)
    s.arrow(*a.p(0, 0), *a.p(2, 3), PURPLE, 2, "6,4")
    triad(s, a, 2, 3, math.pi / 2, 1, "base_link", 10, 14)
    s.circle(*a.p(2, 3.2), 5, BLUE)
    s.text(a.p(2, 3.2)[0] + 10, a.p(2, 3.2)[1] - 2, "lidar_link", 12, BLUE)
    obs = a.p(1, 8.2)
    s.arrow(*a.p(2, 3.2), *obs, BLUE, 2, "6,4")
    s.circle(*obs, 8, ORANGE)
    s.text(obs[0] + 14, obs[1] + 4, "điểm (1, 8.20) trong map", 13, ORANGE, bold=True)

    rows = [
        (BLUE, "1. Trong lidar_link (LiDAR đo được)", "ˢp = (5, 1, 0)"),
        (GREEN, "2. Trong base_link", "ᴮp = ᴮT_S ˢp = (5.20, 1, 0.35)"),
        (PURPLE, "3. Trong map", "ᵂp = R_z(90°) ᴮp + (2, 3, 0) = (1, 8.20, 0.35)"),
    ]
    for i, (col, head, eq) in enumerate(rows):
        y = 140 + i * 100
        s.box(600, y, 356, 70, col, width=2)
        s.text(614, y + 27, head, 14, col, bold=True)
        s.text(614, y + 52, eq, 13)
        if i < 2:
            s.arrow(778, y + 72, 778, y + 98, GRAY)
    s.text(600, 470, "Mẹo kiểm tra: chỉ số ở giữa triệt tiêu", 14, bold=True)
    s.text(600, 496, "ᵂT_B · ᴮT_S = ᵂT_S", 16, PURPLE)
    s.text(600, 536, "Thứ tự nhân không giao hoán:", 13)
    s.text(600, 556, "đảo thứ tự hoặc đảo chiều T là điểm sẽ “bay” sai chỗ.", 13)
    s.text(600, 596, "LiDAR đặt tại (0.20, 0, 0.35) m, không xoay.", 12, GRAY)
    s.save("m00-03-frames.svg")


# ---------------------------------------------------------------- Hình 4
def fig_kinematics():
    s = Svg(980, 800, "Hình 4. Bốn mô hình chuyển động (nhìn từ trên, x hướng lên, y sang trái)",
            "Bài 0.4 §4.2–4.6 · xanh lá: hướng chuyển động · đỏ: trượt · tím: tâm quay tức thời (ICR)")

    def wheel(cx, cy, ang=0.0, color=INK):
        c, n = math.cos(ang), math.sin(ang)
        s.poly([(cx + c * u - n * v, cy + n * u + c * v) for u, v in ((-9, -23), (9, -23), (9, 23), (-9, 23))],
               color, fill=color, opacity=0.85, close=True)

    def panel(x, y, title, lines, color):
        s.box(x, y, 466, 355, "#d0d7de")
        s.text(x + 14, y + 26, title, 15, color, bold=True)
        for i, t in enumerate(lines):
            s.text(x + 14, y + 305 + i * 19, t, 13)

    # P-DD
    panel(16, 70, "P-DD: vi sai (vR > vL nên rẽ trái)",
          ["vx = (vR + vL)/2    wz = (vR − vL)/b    vy = 0", "ICR nằm trên trục bánh, R = vx / wz; quay tại chỗ được."], BLUE)
    cx, cy = 340, 240
    s.box(cx - 55, cy - 60, 110, 120, GRAY, "#eaeef2")
    wheel(cx - 70, cy)
    wheel(cx + 70, cy)
    s.line(90, cy, cx + 70, cy, PURPLE, 1.5, "5,4")
    s.circle(90, cy, 6, PURPLE)
    s.text(90, cy + 22, "ICR", 13, PURPLE, "middle", True)
    s.arrow(cx - 70, cy - 28, cx - 70, cy - 68, GREEN, 3)
    s.text(cx - 76, cy - 74, "vL", 13, GREEN, "end")
    s.arrow(cx + 70, cy - 28, cx + 70, cy - 110, GREEN, 3)
    s.text(cx + 80, cy - 96, "vR", 13, GREEN)
    s.text(200, cy - 8, "R", 14, PURPLE)

    # P-SS
    panel(498, 70, "P-SS: skid-steer (bánh bị ép trượt khi rẽ)",
          ["wz = (vR − vL)/(χ·b),  χ ≥ 1 (thường 1.1–2.5)", "Yaw từ encoder kém tin cậy: lấy wz từ gyro/IMU."], ORANGE)
    cx, cy = 731, 222
    s.box(cx - 55, cy - 80, 110, 160, GRAY, "#eaeef2")
    for dx in (-70, 70):
        for dy in (-48, 48):
            wheel(cx + dx, cy + dy)
            d = 1 if dy < 0 else -1
            s.arrow(cx + dx, cy + dy, cx + dx - d * 46, cy + dy, RED, 2.5)
    s.arrow(cx - 20, cy + 40, cx - 20, cy - 10, GREEN, 3)
    s.arrow(cx + 20, cy + 60, cx + 20, cy - 60, GREEN, 3)
    s.text(cx - 20, cy - 16, "vL", 13, GREEN, "middle")
    s.text(cx + 20, cy - 66, "vR", 13, GREEN, "middle")

    # P-AK
    panel(16, 440, "P-AK: Ackermann (mô hình xe đạp)",
          ["θ̇ = (v/L)·tan δ    R = L / tan δ", "R_min = L / tan δmax (L=0.6 m, 30° → 1.04 m); không quay tại chỗ."], GREEN)
    cx, rear, front = 340, 660, 540
    d = math.radians(28)
    icr = cx - (rear - front) / math.tan(d)
    s.line(cx, rear, cx, front, INK, 3)
    s.line(icr, rear, cx, rear, PURPLE, 1.5, "5,4")
    s.line(icr, rear, cx, front, PURPLE, 1.5, "5,4")
    wheel(cx, rear)
    wheel(cx, front, -d)
    s.arrow(cx, front, cx - 70 * math.sin(d), front - 70 * math.cos(d), GREEN, 3)
    s.line(cx, front - 28, cx, front - 75, GRAY, 1, "3,3")
    s.text(cx - 14, front - 66, "δ", 15, GREEN, "middle")
    s.circle(icr, rear, 6, PURPLE)
    s.text(icr, rear + 22, "ICR", 13, PURPLE, "middle", True)
    s.text((icr + cx) / 2, rear + 18, "R", 14, PURPLE)
    s.text(cx + 16, (rear + front) / 2, "L", 14)
    s.text(cx + 16, rear + 6, "base_link (trục sau)", 12, GRAY)

    # P-OM
    panel(498, 440, "P-OM: mecanum (holonomic)",
          ["vx, vy, wz độc lập: đi ngang, đi chéo, quay.", "Con lăn trượt: σ(vy) thường gấp 2–5 lần σ(vx)."], PURPLE)
    cx, cy = 731, 610
    s.box(cx - 55, cy - 75, 110, 150, GRAY, "#eaeef2")
    # đi ngang sang trái: FL, RR quay lùi; FR, RL quay tới
    for dx, dy, roll, fwd, name in ((-72, -52, 1, -1, "ω1"), (72, -52, -1, 1, "ω2"),
                                    (-72, 52, -1, 1, "ω3"), (72, 52, 1, -1, "ω4")):
        x, y = cx + dx, cy + dy
        s.box(x - 14, y - 28, 28, 56, INK, "white", 3)
        for k in (-16, 0, 16):
            s.line(x - 11, y + k - roll * 9, x + 11, y + k + roll * 9, INK, 2.5)
        ax = x + (-28 if dx < 0 else 28)
        s.arrow(ax, y + 22 * fwd, ax, y - 22 * fwd, ORANGE, 2.5)
        s.text(ax + (-10 if dx < 0 else 10), y + 4, name, 12, ORANGE, "end" if dx < 0 else "start")
    s.arrow(cx + 40, cy, cx - 45, cy, GREEN, 5)
    s.text(cx, cy - 14, "vy > 0", 13, GREEN, "middle", True)
    s.save("m00-04-kinematics.svg")


# ---------------------------------------------------------------- Hình 5
def fig_deadreckoning():
    s = Svg(980, 560, "Hình 5. Dead reckoning: Euler, midpoint và cung tròn chính xác",
            "Bài 0.4 §4.3 và §4.8")
    a = Axes(s, 70, 120, 400, 360, (0, 0.6), (-0.05, 0.25))
    a.frame([0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6], [-0.05, 0, 0.05, 0.1, 0.15, 0.2, 0.25], "x (m)", "y (m)",
            "Một bước Δt = 1 s, v = 0.5, w = 0.5")
    a.curve([(math.sin(0.5 * i / 50), 1 - math.cos(0.5 * i / 50)) for i in range(51)], BLUE, 3)
    for end, col in (((0.5, 0), RED), ((0.5 * math.cos(0.25), 0.5 * math.sin(0.25)), GREEN)):
        s.arrow(*a.p(0, 0), *a.p(*end), col, 2, "6,4")
        s.circle(*a.p(*end), 5, col)
    s.circle(*a.p(math.sin(0.5), 1 - math.cos(0.5)), 5, BLUE)
    s.text(90, 150, "Cung chính xác: (0.479, 0.122)", 13, BLUE, bold=True)
    s.text(90, 172, "Midpoint: (0.485, 0.124), sai ≈ 0.006 m", 13, GREEN, bold=True)
    s.text(90, 194, "Euler: (0.500, 0.000), sai ≈ 0.12 m", 13, RED, bold=True)

    b = Axes(s, 560, 120, 380, 360, (0, 100), (0, 100))
    b.frame(range(0, 101, 20), range(0, 101, 20), "x (m)", "y (m)", "Lỗi hệ thống nhỏ, hậu quả lớn (b = 0.5 m)")
    s.arrow(*b.p(0, 0), *b.p(100, 0), GRAY, 3)
    s.text(*b.p(55, 71), "xám: ý định đi thẳng 100 m", 13, GRAY, bold=True)
    for eps, col, lx, ly in ((0.001, GREEN, 55, 78), (0.003, ORANGE, 55, 85), (0.01, RED, 55, 92)):
        k = eps / 0.5  # rad trên mỗi mét
        a_pts = [(math.sin(k * d) / k, (1 - math.cos(k * d)) / k) for d in range(101)]
        b.curve(a_pts, col, 3)
        s.text(*b.p(lx, ly), f"lệch {eps * 100:g}% → Δθ = {math.degrees(k * 100):.0f}°", 13, col, bold=True)
    s.text(490, 540, "Sai số hướng tích lũy theo quãng đường, nên hiệu chuẩn b và đường kính bánh trước khi chỉnh Nav2.", 13, anchor="middle")
    s.save("m00-05-dead-reckoning.svg")


# ---------------------------------------------------------------- Hình 6
def fig_rep105():
    s = Svg(980, 600, "Hình 6. REP-105: cây TF và vai trò của map, odom, base_link",
            "Bài 0.5 §4.2 · mỗi frame đúng một cha, mỗi cạnh TF đúng một node công bố")

    def node(x, y, name, col):
        s.box(x, y, 150, 38, col, width=2)
        s.text(x + 75, y + 24, name, 14, col, "middle", True)

    node(100, 90, "map", PURPLE)
    node(100, 200, "odom", ORANGE)
    node(100, 310, "base_link", BLUE)
    for y, l1, l2, col in ((128, "AMCL / SLAM", "có thể NHẢY", PURPLE), (238, "odometry / EKF", "liên tục, TRÔI", ORANGE)):
        s.arrow(175, y, 175, y + 72, col, 3)
        s.text(188, y + 30, l1, 13)
        s.text(188, y + 49, l2, 13, col, bold=True)
    for i, name in enumerate(("lidar_link", "imu_link", "gnss_link", "camera_link")):
        x = 16 + i * 106
        s.arrow(175, 348, x + 50, 440, GRAY)
        s.box(x, 442, 100, 32, GRAY)
        s.text(x + 50, 463, name, 12, anchor="middle")
    s.arrow(384, 474, 384, 508, GRAY)
    s.box(310, 510, 148, 32, GRAY)
    s.text(384, 531, "camera_optical_frame", 12, anchor="middle")
    s.text(16, 500, "base_link → *_link: TF tĩnh từ URDF", 13, GRAY)

    for y, title, ylab, col in ((130, "Pose trong odom: mượt nhưng trôi dần", "sai số", ORANGE),
                                (370, "Pose trong map: không trôi dài hạn nhưng nhảy", "sai số", PURPLE)):
        a = Axes(s, 520, y, 440, 150, (0, 10), (-0.1, 1.0))
        a.frame(range(0, 11, 2), [0, 0.5, 1.0], "thời gian", ylab, title)
        pts = []
        for i in range(501):
            t = i / 50
            drift = 0.09 * t
            if col == ORANGE:
                pts.append((t, drift))
            else:
                pts.append((t, 0.09 * (t % 2.5) + 0.02))
        a.curve(pts, col, 3)
    s.text(520, 565, "Controller và local costmap dùng odom; planner, goal và global costmap dùng map.", 13)
    s.text(520, 585, "Đồ thị sai số chỉ mang tính minh họa.", 12, GRAY)
    s.save("m00-06-rep105-tf.svg")


if __name__ == "__main__":
    for f in (fig_covariance, fig_bayes, fig_frames, fig_kinematics, fig_deadreckoning, fig_rep105):
        f()
    imgs = "\n".join(f'<p><img src="{p.name}" style="max-width:100%"></p>' for p in sorted(OUT.glob("m00-*.svg")))
    (OUT / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>M00: hình minh họa</title>\n' + imgs + "\n", encoding="utf-8")

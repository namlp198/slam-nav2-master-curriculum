"""Sinh 4 hình minh họa SVG trực quan cho học phần M03 (Kiến trúc ROS 2 Nav2).

Chạy từ thư mục gốc repo:
    python slam-nav2-master-curriculum/03-nav2/assets/make_figures.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))

from svgplot import (  # noqa: E402
    AQUA,
    AQUA_L,
    AXIS,
    BLUE,
    BLUE_L,
    GRAY_L,
    INK,
    MUTED,
    ORANGE,
    ORANGE_L,
    RED,
    YELLOW,
    Fig,
    linspace,
)

OUT = Path(__file__).resolve().parent


def save(name: str, fig: Fig) -> None:
    (OUT / name).write_text(fig.svg(), encoding="utf-8")
    print(f"Wrote {OUT / name}")


def fig_01_costmap_inflation_doorway() -> None:
    """3.1 & 3.2: Costmap Inflation 0..254 và bài toán chỉnh k để chui qua cửa hẹp 0.9 m."""
    fig = Fig(860, 320, "Costmap Inflation 0–254 và bài toán chỉnh cost_scaling_factor qua cửa hẹp")
    fig.text(430, 24, "Costmap thực chiến: Chỉnh cost_scaling_factor (k) để robot rộng 0.6 m chịu chui qua cửa 0.9 m", 14, INK, "middle", bold=True)

    # Left: Exponential decay curves k=3 vs k=10
    ax = fig.axes(
        65, 65, 370, 195,
        xlim=(0, 0.8), ylim=(0, 270),
        title="A. Hàm suy giảm chi phí cost(d) = 252·e^(−k(d − r_ins))",
        xlabel="Khoảng cách từ tâm robot tới tường d (m)",
        ylabel="Giá trị Costmap (0–254)",
        xticks=(0, 0.3, 0.45, 0.6, 0.8),
        yticks=(0, 56, 160, 253),
    )
    # Inscribed zone d <= 0.3
    x03 = ax.px(0.3)
    fig.rect(ax.x, ax.y, x03 - ax.x, ax.h, fill="#fde8e8", c="none")
    fig.text((ax.x + x03) / 2, ax.y + 30, "Inscribed\n(253)\nVA CHẠM!", 9.8, RED, "middle", bold=True)

    ds = linspace(0.3, 0.8, 80)
    c_k3 = [252 * math.exp(-3.0 * (d - 0.3)) for d in ds]
    c_k10 = [252 * math.exp(-10.0 * (d - 0.3)) for d in ds]
    ax.line([0, 0.3], [253, 253], RED, 2.5)
    ax.line(ds, c_k3, ORANGE, 2.5)
    ax.line(ds, c_k10, AQUA, 2.5)

    # Mark doorway center d = 0.45 m
    x45 = ax.px(0.45)
    fig.path([(x45, ax.y), (x45, ax.y + ax.h)], BLUE, 1.4, dash="4 3")
    fig.circle(x45, ax.py(160.7), 4.5, fill=ORANGE, c="#fff")
    fig.circle(x45, ax.py(56.2), 4.5, fill=AQUA, c="#fff")
    fig.text(x45 + 6, ax.py(160.7) - 6, "k=3 → 160 (quá đắt!)", 9.8, ORANGE, bold=True)
    fig.text(x45 + 6, ax.py(56.2) - 6, "k=10 → 56 (chui qua êm!)", 9.8, AQUA, bold=True)

    # Right: Doorway geometry
    rx, ry, rw, rh = 465, 65, 370, 195
    fig.rect(rx, ry, rw, rh, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(rx + rw / 2, ry + 20, "B. Hình học cửa hẹp 0.9 m (r_ins = 0.30 m)", 11.5, BLUE, "middle", bold=True)

    # Top and bottom walls forming doorway
    fig.rect(rx + 150, ry + 36, 70, 32, fill="#555", c=INK)
    fig.rect(rx + 150, ry + 152, 70, 32, fill="#555", c=INK)
    # Inflation halos
    fig.rect(rx + 145, ry + 68, 80, 22, fill=ORANGE_L, c="none")
    fig.rect(rx + 145, ry + 130, 80, 22, fill=ORANGE_L, c="none")
    # Robot passing through center
    fig.circle(rx + 185, ry + 110, 22, fill=BLUE_L, c=BLUE, w=1.8)
    fig.arrow(rx + 60, ry + 110, rx + 310, ry + 110, AQUA, 2.2)
    fig.text(rx + 185, ry + 114, "AMR", 9.5, BLUE, "middle", bold=True)
    fig.text(rx + 285, ry + 96, "Còn dư 15 cm\nmỗi bên!", 9.8, AQUA, "middle", bold=True)
    fig.text(rx + rw / 2, ry + rh + 16, "k nhỏ → thung lũng giữa cửa bị lấp đầy chi phí cao → Planner né đi vòng!", 9.8, MUTED, "middle")

    save("m03-01-costmap-inflation-doorway.svg", fig)


def fig_02_planners_kinematics() -> None:
    """3.3 & 3.5: So sánh Smac2D / NavFn vs Smac Hybrid-A* (Ackermann R_min)."""
    fig = Fig(860, 305, "Lập kế hoạch toàn cục theo động học: 2D Grid vs. Smac Hybrid-A* (Ackermann)")
    fig.text(430, 24, "Lập kế hoạch Toàn cục: Chọn đúng Planner theo mô hình chuyển động (Profile)", 14.2, INK, "middle", bold=True)

    # Left: 2D Planner (NavFn / Smac2D)
    fig.rect(25, 52, 395, 230, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(222, 72, "A. NavFn / Smac2D (Chỉ dùng cho P-DD, P-OM, P-LG)", 11.2, BLUE, "middle", bold=True)
    fig.rect(185, 115, 70, 90, fill="#dde1e6", c=AXIS)
    fig.text(220, 163, "Vật cản", 10, MUTED, "middle")
    # Sharp 90-degree path
    fig.path([(65, 230), (140, 230), (140, 95), (355, 95)], BLUE, 2.6)
    fig.circle(65, 230, 5, fill=AQUA, c="#fff")
    fig.circle(355, 95, 5, fill=RED, c="#fff")
    fig.text(140, 248, "Góc gãy 90° (xoay tại chỗ được)", 9.8, BLUE, "middle", bold=True)
    fig.text(222, 268, "⚠ Xe Ackermann (P-AK) KHÔNG THỂ bám đường góc gãy này!", 9.8, RED, "middle", bold=True)

    # Right: Smac Hybrid-A* (Ackermann R_min + Reversing Cusp)
    rx, ry, rw, rh = 445, 52, 390, 230
    fig.rect(rx, ry, rw, rh, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(rx + rw / 2, ry + 20, "B. SmacPlannerHybrid / State Lattice (Bắt buộc cho P-AK)", 11.2, ORANGE, "middle", bold=True)
    fig.rect(rx + 155, 115, 70, 90, fill="#dde1e6", c=AXIS)
    fig.text(rx + 190, 163, "Vật cản", 10, MUTED, "middle")
    # Smooth Reeds-Shepp / Dubins arc respecting R_min
    arc = [(rx + 45, 230), (rx + 85, 224), (rx + 112, 198), (rx + 122, 155), (rx + 135, 118), (rx + 175, 96), (rx + 335, 95)]
    fig.path(arc, ORANGE, 2.8)
    fig.circle(rx + 45, 230, 5, fill=AQUA, c="#fff")
    fig.circle(rx + 335, 95, 5, fill=RED, c="#fff")
    fig.text(rx + 100, 145, "Bán kính\nR ≥ R_min", 10, ORANGE, "middle", bold=True)
    fig.text(rx + rw / 2, 268, "Tôn trọng động học (Dubins / Reeds-Shepp có lùi) & kiểm tra footprint xoay!", 9.8, AQUA, "middle", bold=True)

    save("m03-02-planners-kinematics.svg", fig)


def fig_03_controllers_rpp_mppi() -> None:
    """3.4 & 3.6: Pure Pursuit hình học cung tròn & MPPI lấy mẫu quỹ đạo trọng số mũ."""
    fig = Fig(860, 320, "Điều khiển cục bộ Nav2: Hình học Pure Pursuit (RPP) và lấy mẫu quỹ đạo MPPI")
    fig.text(430, 24, "Điều khiển Cục bộ: Cung tròn Pure Pursuit (κ = 2y_L/L²) và Lấy mẫu Trọng số Mũ MPPI", 14, INK, "middle", bold=True)

    # Left: Pure Pursuit geometry
    fig.rect(25, 52, 395, 245, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(222, 72, "A. Regulated Pure Pursuit: κ = 2·y_L / L²", 11.5, BLUE, "middle", bold=True)
    # Path curve
    fig.path([(70, 240), (160, 180), (260, 145), (375, 130)], MUTED, 2.0, dash="5 4")
    # Robot at (90, 235)
    rx0, ry0 = 95, 235
    fig.rect(rx0 - 18, ry0 - 12, 36, 24, fill=BLUE_L, c=BLUE, sw=1.6, r=4)
    # Lookahead point
    lx, ly = 260, 145
    fig.circle(lx, ly, 5.5, fill=RED, c="#fff", w=1.5)
    fig.text(lx + 8, ly - 8, "Điểm Lookahead\n(x_L, y_L)", 9.8, RED, bold=True)
    # Chord L
    fig.path([(rx0, ry0), (lx, ly)], ORANGE, 1.8, dash="4 3")
    fig.text(185, 206, "L", 11, ORANGE, bold=True)
    # Circular arc
    arc_pp = [(rx0, ry0), (145, 212), (190, 185), (230, 162), (lx, ly)]
    fig.path(arc_pp, AQUA, 2.6)
    fig.text(222, 276, "L nhỏ → bám sát nhưng dễ lắc  |  L lớn → mượt nhưng cắt góc cua", 9.8, INK, "middle", bold=True)

    # Right: MPPI trajectory rollouts
    rx, ry, rw, rh = 445, 52, 390, 245
    fig.rect(rx, ry, rw, rh, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(rx + rw / 2, ry + 20, "B. MPPI: K = 2000 quỹ đạo mẫu, trọng số w_k ∝ e^(−S_k/λ)", 11.2, ORANGE, "middle", bold=True)

    # Obstacle in middle
    fig.circle(rx + 215, 165, 24, fill="#fde8e8", c=RED, w=1.6)
    fig.text(rx + 215, 169, "Vật cản", 9.5, RED, "middle", bold=True)

    sx, sy = rx + 50, 180
    fig.rect(sx - 15, sy - 10, 30, 20, fill=BLUE_L, c=BLUE, sw=1.5, r=4)
    # Bad trajectories hitting obstacle (low weight)
    for dy in (-10, 5, 20):
        fig.path([(sx + 15, sy), (rx + 135, sy + dy * 0.5), (rx + 210, 165 + dy * 0.6)], "#ccc", 1.2)
    # Good trajectories curving smoothly above obstacle (high weight)
    for dy in (-55, -42, -30):
        fig.path([(sx + 15, sy), (rx + 130, sy + dy * 0.7), (rx + 225, 115 + dy * 0.25), (rx + 345, 130)], ORANGE_L, 1.8)
    # Weighted average optimal control trajectory
    fig.path([(sx + 15, sy), (rx + 130, 145), (rx + 225, 108), (rx + 345, 128)], AQUA, 3.0)
    fig.text(rx + 260, 96, "Quỹ đạo tối ưu Σ w_k·u_k", 10, AQUA, "middle", bold=True)
    fig.text(rx + rw / 2, 276, "Hỗ trợ trực tiếp DiffDrive, Omni & Ackermann; không cần đạo hàm costmap!", 9.8, INK, "middle", bold=True)

    save("m03-03-controllers-rpp-mppi.svg", fig)


def fig_04_safety_layers_adapter() -> None:
    """3.7 & 3.8: Kiến trúc Bảo vệ Đa tầng (Tầng 0..4) & Motion Command Adapter."""
    fig = Fig(860, 325, "Kiến trúc Bảo vệ An toàn 5 tầng (Defense-in-Depth) và Motion Command Adapter")
    fig.text(430, 24, "An toàn Đa tầng (Mạch T1): Phần mềm Nav2 là lớp mềm — E-Stop cơ khí (Tầng 0) mới là lớp cuối!", 14, INK, "middle", bold=True)

    layers = [
        ("Tầng 4 — Lập kế hoạch chủ động", "Costmap Inflation, KeepoutFilter, Địa hình 2.5D, Ngân sách Trôi GNSS", BLUE_L, BLUE),
        ("Tầng 3 — Phản xạ nhận thức trực tiếp", "Nav2 CollisionMonitor đọc thẳng điểm LiDAR thô (Vùng Slowdown → Stop)", AQUA_L, AQUA),
        ("Tầng 2 — Motion Command Adapter", "Watchdog 150 ms (TwistStamped), kẹp giới hạn động học, ưu tiên tay cầm", "#e8e3ff", "#6c5ce7"),
        ("Tầng 1 — Vi điều khiển / Driver hãng", "Watchdog phần cứng ECU/CAN, bảo vệ quá dòng, chống lật góc nghiêng", ORANGE_L, ORANGE),
        ("Tầng 0 — ĐỘC LẬP PHẦN CỨNG (STO)", "Nút E-Stop cơ khí / Laser an toàn cắt nguồn động lực KHÔNG QUA LINUX/ROS!", "#fde8e8", RED),
    ]
    y = 52
    for title, desc, fill, col in layers:
        fig.rect(35, y, 790, 46, fill=fill, c=col, sw=1.6, r=7)
        fig.text(52, y + 19, title, 11.5, col, bold=True)
        fig.text(52, y + 37, desc, 10.5, INK)
        y += 54

    save("m03-04-safety-layers-adapter.svg", fig)


def main() -> None:
    fig_01_costmap_inflation_doorway()
    fig_02_planners_kinematics()
    fig_03_controllers_rpp_mppi()
    fig_04_safety_layers_adapter()


if __name__ == "__main__":
    main()

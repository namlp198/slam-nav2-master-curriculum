"""Sinh 5 hình minh họa SVG trực quan cho học phần M04 (Định vị & Hợp nhất Cảm biến).

Chạy từ thư mục gốc repo:
    python slam-nav2-master-curriculum/04-localization-fusion/assets/make_figures.py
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
)

OUT = Path(__file__).resolve().parent


def save(name: str, fig: Fig) -> None:
    (OUT / name).write_text(fig.svg(), encoding="utf-8")
    print(f"Wrote {OUT / name}")


def fig_01_dual_frame_localization() -> None:
    """4.1 & 4.6: Kiến trúc hai khung REP-105 (map -> odom -> base_link)."""
    fig = Fig(860, 325, "Kiến trúc Định vị Hai Khung (REP-105): Tách liên tục cục bộ khỏi hiệu chỉnh toàn cục")
    fig.text(430, 24, "Bất biến REP-105: Điều khiển chạy trên odom (mượt), Hiệu chỉnh nhảy chỉ xảy ra ở map → odom", 14, INK, "middle", bold=True)

    # Left: TF Tree and roles
    fig.rect(25, 52, 390, 250, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(220, 74, "A. Cây tọa độ TF2 & Quyền sở hữu duy nhất", 12, BLUE, "middle", bold=True)

    fig.box(220, 114, 175, 42, "map (Khung toàn cục)|Gốc bản đồ / ENU cố định", fill=ORANGE_L, c=ORANGE, size=10.5)
    fig.arrow(220, 136, 220, 168, ORANGE, 2.0)
    fig.text(320, 155, "ekf_global / AMCL / NDT\n(CÓ THỂ nhảy bước)", 9.8, ORANGE, "middle", bold=True)

    fig.box(220, 192, 175, 42, "odom (Khung cục bộ)|Liên tục, trơn, trôi chậm", fill=AQUA_L, c=AQUA, size=10.5)
    fig.arrow(220, 214, 220, 246, AQUA, 2.0)
    fig.text(320, 232, "ekf_local (Odom+IMU/LIO)\n(TUYỆT ĐỐI không nhảy)", 9.8, AQUA, "middle", bold=True)

    fig.box(220, 270, 175, 40, "base_link (Thân robot)|Gắn Local Costmap & Controller", fill=BLUE_L, c=BLUE, size=10.5)

    # Right: Trajectory illustration showing odom drift vs map correction
    ax = fig.axes(
        470, 68, 360, 200,
        xlim=(0, 25), ylim=(-1.5, 4.5),
        title="B. Quỹ đạo thực vs Odom trôi vs Sau hiệu chỉnh map → odom",
        xlabel="Quãng đường X (m)",
        ylabel="Độ lệch ngang Y (m)",
        xticks=(0, 5, 10, 15, 20, 25),
        yticks=(-1, 0, 1, 2, 3, 4),
    )
    # Ground truth straight line y = 0.5
    ax.line([0, 25], [0.5, 0.5], INK, 2.0, dash="5 4")
    # Odom drifts smoothly upward
    xs = [0, 5, 10, 15, 20, 25]
    ys_odom = [0.5, 0.7, 1.15, 1.85, 2.75, 3.8]
    ax.line(xs, ys_odom, AQUA, 2.4)
    # Global corrected pose jumps back at x=15 when map/GNSS updates
    ax.line([0, 5, 10, 14.9, 15.0, 20, 25], [0.5, 0.7, 1.15, 1.83, 0.55, 0.68, 0.52], ORANGE, 2.4)

    p15x, p15y = ax.px(15), ax.py(1.2)
    fig.text(p15x + 8, p15y, "Nhảy map→odom\n(−1.28 m)", 10, ORANGE, bold=True)
    fig.text(ax.px(18), ax.py(3.4), "odom trôi mượt", 10.5, AQUA, bold=True)
    fig.text(ax.px(2), ax.py(0.1), "Quỹ đạo thật (GT)", 10, INK)

    save("m04-01-dual-frame-localization.svg", fig)


def fig_02_wheel_slip_icr() -> None:
    """4.2 & 4.3: Trượt ngang P-SS (dịch ICR) & Kiểm định Mahalanobis chi-squared."""
    fig = Fig(860, 320, "Trượt ngang bánh xích (dịch ICR) và Cổng lọc Mahalanobis khi hợp nhất IMU–Odometry")
    fig.text(430, 24, "Thực tế Odometry: Bánh xích trượt làm sai góc yaw & Cổng lọc χ² chặn cú trượt giả", 14.5, INK, "middle", bold=True)

    # Left: Skid-steer ICR shift
    fig.rect(25, 52, 385, 245, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(217, 72, "A. P-SS (Skid-Steer): Tâm quay tức thời (ICR) dịch ra ngoài", 11.5, ORANGE, "middle", bold=True)

    # Robot chassis
    cx, cy = 217, 175
    fig.rect(cx - 58, cy - 38, 116, 76, fill=BLUE_L, c=BLUE, sw=1.8, r=8)
    # Tracks / 4 wheels
    for dx in (-42, 22):
        fig.rect(cx + dx, cy - 52, 24, 14, fill="#444", c=INK, sw=1, r=3)
        fig.rect(cx + dx, cy + 38, 24, 14, fill="#444", c=INK, sw=1, r=3)

    # Nominal track width b vs Effective B_eff = chi * b
    fig.path([(cx - 75, cy - 45), (cx - 75, cy + 45)], BLUE, 1.5)
    fig.text(cx - 82, cy + 4, "b (hình học)", 10, BLUE, "end", bold=True)

    fig.path([(cx + 85, cy - 75), (cx + 85, cy + 75)], RED, 1.8, dash="4 3")
    fig.circle(cx + 85, cy - 75, 4, fill=RED, c="#fff")
    fig.circle(cx + 85, cy + 75, 4, fill=RED, c="#fff")
    fig.text(cx + 94, cy - 68, "ICR_trái", 9.8, RED)
    fig.text(cx + 94, cy + 74, "ICR_phải", 9.8, RED)
    fig.text(cx + 94, cy + 4, "B_eff = χ·b\n(χ ≈ 1.4–2.5)", 10, RED, bold=True)

    fig.text(217, 275, "Encoder báo ω = (vR − vL)/b (quá lớn!) → Phải tin Gyro IMU cho ω_z", 10.5, INK, "middle", bold=True)

    # Right: Mahalanobis d^2 gating plot
    ax = fig.axes(
        470, 68, 360, 195,
        xlim=(0, 30), ylim=(0, 18),
        title="B. Kiểm định Mahalanobis d² = νᵀ S⁻¹ ν (2 DoF, ngưỡng χ² = 9.21)",
        xlabel="Thời gian t (s)",
        ylabel="Khoảng cách Mahalanobis d²",
        xticks=(0, 5, 10, 15, 20, 25, 30),
        yticks=(0, 5, 9.21, 15),
    )
    y_gate = ax.py(9.21)
    fig.rect(ax.x, ax.y, ax.w, y_gate - ax.y, fill="#fde8e8", c="none")
    fig.path([(ax.x, y_gate), (ax.x + ax.w, y_gate)], RED, 1.6, dash="5 4")
    fig.text(ax.x + 8, y_gate - 7, "Ngưỡng bác bỏ χ² (99%): 9.21", 10, RED, bold=True)

    ts = list(range(0, 31, 2))
    d2 = [1.2, 2.1, 1.8, 3.0, 2.4, 1.9, 14.8, 16.2, 2.2, 1.7, 2.5, 1.4, 2.8, 2.0, 1.6, 2.1]
    ax.line(ts, d2, BLUE, 2.0)
    for t, val in zip(ts, d2):
        col = RED if val > 9.21 else AQUA
        fig.circle(ax.px(t), ax.py(val), 4, fill=col, c="#fff", w=1.2)

    fig.text(ax.px(14), ax.py(15.5) + 18, "Bánh trượt / GNSS nhảy → BÁC BỎ!", 10.2, RED, bold=True)
    save("m04-02-wheel-slip-icr.svg", fig)


def fig_03_gnss_rtk_enu() -> None:
    """4.4: Chuyển đổi LLA -> ENU, Cánh tay đòn anten (lever arm) và các mức RTK."""
    fig = Fig(860, 325, "GNSS/RTK: Tọa độ ENU, sai số cánh tay đòn (lever arm) và 4 mức chất lượng fix")
    fig.text(430, 24, "GNSS & RTK ngoài thực tế: Bù cánh tay đòn anten & phân biệt 4 cấp độ chính xác", 14.5, INK, "middle", bold=True)

    # Left: Lever arm tilt error illustration
    fig.rect(25, 52, 385, 250, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(217, 72, "A. Hiệu ứng Cánh tay đòn (Lever Arm) khi robot nghiêng 10°", 11.5, BLUE, "middle", bold=True)

    # Ground line tilted 10 deg
    bx, by = 190, 235
    fig.path([(60, 258), (360, 205)], AXIS, 2.0)
    # Robot body tilted
    fig.rect(bx - 42, by - 26, 84, 34, fill=BLUE_L, c=BLUE, sw=1.6, r=5)
    fig.circle(bx, by - 9, 4, fill=BLUE, c="#fff")
    fig.text(bx, by + 22, "base_link (tâm xe)", 10, BLUE, "middle", bold=True)

    # Vertical reference vs tilted mast (h = 1.0 m)
    fig.path([(bx, by - 9), (bx, by - 125)], MUTED, 1.4, dash="4 3")
    ant_x, ant_y = bx + 28, by - 122
    fig.path([(bx, by - 9), (ant_x, ant_y)], ORANGE, 2.4)
    fig.circle(ant_x, ant_y, 7, fill=ORANGE, c="#fff", w=1.5)
    fig.text(ant_x + 12, ant_y + 4, "Anten RTK\n(cao 1.0 m)", 10, ORANGE, bold=True)

    # Horizontal displacement arrow
    fig.arrow(bx, by - 134, ant_x, by - 134, RED, 1.8, head=6)
    fig.text((bx + ant_x) / 2 + 12, by - 144, "Δx = 17.4 cm!", 10.5, RED, "middle", bold=True)
    fig.text(217, 286, "p_base = p_ant − R_WB · r_lever  (bắt buộc bù bằng hướng IMU!)", 10.2, INK, "middle", bold=True)

    # Right: 4 levels of RTK accuracy (log-scale conceptual bars)
    rx, ry, rw, rh = 440, 52, 395, 250
    fig.rect(rx, ry, rw, rh, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(rx + rw / 2, ry + 20, "B. Sai số ngang điển hình (95%) theo trạng thái Fix", 11.5, INK, "middle", bold=True)

    levels = [
        ("G0: RTK Fixed", "0.02 m (2 cm)", 28, AQUA, "Khóa nguyên chu kỳ pha sóng mang"),
        ("G1: RTK Float", "0.30 m (30 cm)", 95, BLUE, "Dưới tán cây / mất khóa nguyên"),
        ("G2: DGPS / SBAS", "1.0 m", 175, ORANGE, "Chỉ dùng mã giả có hiệu chỉnh"),
        ("G2/G3: Standalone", "2.5 – 5.0 m", 295, RED, "Đa đường nhà cao tầng — CẤM hợp nhất!"),
    ]
    cy = ry + 48
    for name, err, w, col, desc in levels:
        fig.text(rx + 18, cy, name, 11, col, bold=True)
        fig.text(rx + rw - 18, cy, err, 11, INK, "end", bold=True)
        fig.rect(rx + 18, cy + 7, rw - 36, 14, fill=GRAY_L, c="none", r=3)
        fig.rect(rx + 18, cy + 7, w, 14, fill=col, c="none", r=3)
        fig.text(rx + 18, cy + 34, desc, 9.8, MUTED)
        cy += 50

    save("m04-03-gnss-rtk-enu.svg", fig)


def fig_04_gnss_policy_drift() -> None:
    """4.5: Ngân sách trôi (Drift Budget) & Độ trễ nâng cấp (Hysteresis)."""
    fig = Fig(860, 320, "Chính sách GNSS G0–G3: Ngân sách trôi và Độ trễ nâng cấp (Hysteresis)")
    fig.text(430, 24, "Chính sách Chất lượng GNSS: Phản ứng xấu đi ngay lập tức, Tốt lên giữ trễ & Dừng đúng Ngân sách Trôi", 13.8, INK, "middle", bold=True)

    # Left: Drift error growth vs distance
    ax = fig.axes(
        65, 65, 365, 195,
        xlim=(0, 45), ylim=(0, 0.70),
        title="A. Sai số ngang e(d) khi chạy mù không GNSS (τ = 0.5 m, p = 1%, γ = 1.5)",
        xlabel="Quãng đường đi mù d (m)",
        ylabel="Sai số ngang ước lượng (m)",
        xticks=(0, 10, 20, 27, 30, 40),
        yticks=(0, 0.2, 0.4, 0.5, 0.6),
    )
    # Corridor limit tau = 0.5 m
    ytau = ax.py(0.50)
    fig.rect(ax.x, ax.y, ax.w, ytau - ax.y, fill="#fde8e8", c="none")
    fig.path([(ax.x, ytau), (ax.x + ax.w, ytau)], RED, 1.6, dash="5 4")
    fig.text(ax.x + 8, ytau - 7, "Biên hành lang τ = 0.50 m (RA NGOÀI LÀ NGUY HIỂM!)", 9.8, RED, bold=True)

    # Conservative drift curve: 0.05 + 1.5 * 0.01 * d
    ax.line([0, 40], [0.05, 0.05 + 0.015 * 40], RED, 2.4)
    # Nominal drift curve: 0.05 + 0.01 * d
    ax.line([0, 45], [0.05, 0.05 + 0.01 * 45], BLUE, 2.0, dash="4 3")

    # Stop margin 0.9 * D_budget = 27 m
    x27 = ax.px(27)
    fig.path([(x27, ax.y), (x27, ax.y + ax.h)], AQUA, 1.8, dash="4 3")
    fig.circle(x27, ax.py(0.05 + 0.015 * 27), 5, fill=AQUA, c="#fff", w=1.5)
    fig.text(x27 - 6, ax.y + 130, "Dừng ở 0.9·D\n(27 m)", 10, AQUA, "end", bold=True)

    fig.legend(ax.x + 8, ax.y + ax.h - 36, [
        (RED, "Biên bảo thủ (γ = 1.5): chạm τ ở D = 30 m"),
        (BLUE, "Trôi danh nghĩa (p = 1%)"),
    ], gap=15)

    # Right: Hysteresis G0 <-> G1 <-> G2 <-> G3
    rx, ry, rw, rh = 465, 65, 370, 195
    fig.rect(rx, ry, rw, rh, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(rx + rw / 2, ry + 20, "B. Máy trạng thái có độ trễ (Hysteresis)", 11.5, INK, "middle", bold=True)

    xs = [rx + 55, rx + 145, rx + 235, rx + 320]
    ys = ry + 92
    states = [("G0|Tốt", AQUA_L, AQUA), ("G1|Float", BLUE_L, BLUE), ("G2|Kém", ORANGE_L, ORANGE), ("G3|Mất", "#fde8e8", RED)]
    for x, (lbl, fill, col) in zip(xs, states):
        fig.box(x, ys, 68, 48, lbl, fill=fill, c=col, size=10.5)

    # Fast downgrade arrows (top)
    for i in range(3):
        fig.arrow(xs[i] + 35, ys - 12, xs[i + 1] - 35, ys - 12, RED, 1.8, head=6)
    fig.text(rx + rw / 2, ys - 32, "Xấu đi → Chuyển NGAY LẬP TỨC (0 s)", 10.5, RED, "middle", bold=True)

    # Slow upgrade arrows (bottom)
    for i in range(3):
        fig.arrow(xs[i + 1] - 35, ys + 12, xs[i] + 35, ys + 12, AQUA, 1.8, head=6)
    fig.text(rx + rw / 2, ys + 44, "Tốt lên → Giữ ổn định hold_up ≥ 5 s", 10.5, AQUA, "middle", bold=True)

    fig.text(rx + rw / 2, ry + rh - 16, "Tránh chập chờn khi Fixed chớp tắt dưới tán cây!", 10, MUTED, "middle")
    save("m04-04-gnss-policy-drift.svg", fig)


def fig_05_indoor_outdoor_handover() -> None:
    """4.7 & 4.8: Chuyển tiếp Trong nhà <-> Ngoài trời qua vùng đệm chồng lấp."""
    fig = Fig(860, 300, "Chuyển tiếp Trong nhà ↔ Ngoài trời qua vùng chồng lấp (Overlap Zone)")
    fig.text(430, 24, "Bàn giao Trong nhà ↔ Ngoài trời: Vùng chồng lấp (Overlap Zone) giúp map → odom không nhảy bậc", 14, INK, "middle", bold=True)

    # Indoor zone
    fig.rect(25, 58, 250, 175, fill="#eef5ff", c=BLUE, sw=1.5, r=6)
    fig.text(150, 80, "TRONG NHÀ (Indoor)", 12, BLUE, "middle", bold=True)
    fig.text(150, 102, "Bản đồ LiDAR 3D/2D (NDT/AMCL)", 10.5, INK, "middle")
    fig.text(150, 120, "GNSS: G3 (Mất sóng)", 10, MUTED, "middle")
    fig.box(150, 175, 195, 52, "Trọng số nguồn toàn cục:|LiDAR = 1.0  |  GNSS = 0.0", fill="#fff", c=BLUE, size=10.5)

    # Overlap / Doorway zone
    fig.rect(285, 58, 290, 175, fill="#f2fbf7", c=AQUA, sw=2.0, r=6)
    fig.text(430, 80, "VÙNG CHỒNG LẤP (Cửa kho ±5 m)", 12, AQUA, "middle", bold=True)
    fig.text(430, 102, "CẢ LiDAR bản đồ VÀ RTK đều tốt", 10.5, INK, "middle")
    fig.text(430, 120, "Kiểm tra nhất quán ||T_map − T_gnss|| < 0.3 m", 10, AQUA, "middle", bold=True)
    fig.box(430, 175, 240, 52, "Chuyển trọng số mượt + Hysteresis:|Làm mượt map→odom ≤ 0.1 m/s", fill="#fff", c=AQUA, size=10.5)

    # Outdoor zone
    fig.rect(585, 58, 250, 175, fill="#fff6ed", c=ORANGE, sw=1.5, r=6)
    fig.text(710, 80, "NGOÀI TRỜI (Outdoor)", 12, ORANGE, "middle", bold=True)
    fig.text(710, 102, "RTK Fixed (G0) + LIO/Odom", 10.5, INK, "middle")
    fig.text(710, 120, "Ít tường phẳng / Sân rộng", 10, MUTED, "middle")
    fig.box(710, 175, 195, 52, "Trọng số nguồn toàn cục:|LiDAR = 0.2  |  GNSS = 0.8", fill="#fff", c=ORANGE, size=10.5)

    # Robot path arrow across all 3 zones
    fig.arrow(80, 256, 780, 256, INK, 2.2)
    fig.text(430, 278, "Bản đồ trong nhà phải được Geo-reference khớp gốc ENU ngoài trời (cùng 1 khung tọa độ map duy nhất)", 11, INK, "middle", bold=True)

    save("m04-05-indoor-outdoor-handover.svg", fig)


def main() -> None:
    fig_01_dual_frame_localization()
    fig_02_wheel_slip_icr()
    fig_03_gnss_rtk_enu()
    fig_04_gnss_policy_drift()
    fig_05_indoor_outdoor_handover()


if __name__ == "__main__":
    main()

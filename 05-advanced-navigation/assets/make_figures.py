"""Sinh 5 hình minh họa SVG trực quan cho học phần M05 (Điều hướng Nâng cao).

Chạy từ thư mục gốc repo:
    python slam-nav2-master-curriculum/05-advanced-navigation/assets/make_figures.py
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


def fig_01_dynamic_ttc_stopping() -> None:
    """5.1: Vật cản động, Thời gian tới va chạm (TTC) & Quãng dừng an toàn."""
    fig = Fig(860, 320, "Xử lý chướng ngại động: Thời gian tới va chạm (TTC) và Quãng đường dừng")
    fig.text(430, 24, "Chướng ngại động: Dự đoán quỹ đạo người đi bộ & Khóa tốc độ theo quãng dừng d_stop(v)", 14.2, INK, "middle", bold=True)

    # Left: Blind corner dynamic crossing scenario
    fig.rect(25, 52, 395, 245, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(222, 72, "A. Tình huống thực tế: Người đi bộ cắt ngang tại góc khuất", 11.5, BLUE, "middle", bold=True)

    # Wall creating blind corner
    fig.rect(220, 90, 185, 85, fill="#dde1e6", c=AXIS, sw=1.2)
    fig.text(312, 136, "Kệ hàng / Tường khuất", 11, MUTED, "middle", bold=True)

    # Robot approaching from left
    fig.rect(55, 200, 56, 36, fill=BLUE_L, c=BLUE, sw=1.8, r=6)
    fig.text(83, 222, "AMR", 10.5, BLUE, "middle", bold=True)
    fig.arrow(113, 218, 225, 218, BLUE, 2.2)
    fig.text(165, 208, "v_r = 1.2 m/s", 10, BLUE, "middle", bold=True)

    # Pedestrian emerging from corner
    fig.circle(210, 165, 11, fill=ORANGE, c="#fff", w=1.5)
    fig.text(175, 152, "Người đi bộ", 10, ORANGE, "end", bold=True)
    fig.arrow(210, 177, 210, 245, ORANGE, 2.0, dash="4 3")
    fig.text(222, 200, "v_p = 1.4 m/s\n(dự đoán 1.5 s)", 9.5, ORANGE)

    # Predicted collision zone
    fig.circle(210, 218, 22, fill="#fde8e8", c=RED, w=1.5)
    fig.text(295, 265, "Vùng xung đột TTC = 1.6 s\n→ Giảm tốc sớm trước góc khuất!", 10.2, RED, "middle", bold=True)

    # Right: d_stop(v) vs velocity for dry vs wet floor
    ax = fig.axes(
        480, 68, 350, 195,
        xlim=(0, 2.5), ylim=(0, 3.6),
        title="B. Quãng dừng d_stop(v) = v·L + v²/(2a) + m  (L=0.25s, m=0.3m)",
        xlabel="Vận tốc robot v (m/s)",
        ylabel="Quãng dừng an toàn d_stop (m)",
        xticks=(0, 0.5, 1.0, 1.5, 2.0, 2.5),
        yticks=(0, 1.0, 2.0, 3.0),
    )
    vs = linspace(0, 2.5, 80)
    d_dry = [v * 0.25 + v * v / (2 * 2.0) + 0.3 for v in vs]  # a = 2.0
    d_wet = [v * 0.25 + v * v / (2 * 1.0) + 0.3 for v in vs]  # a = 1.0
    ax.line(vs, d_dry, AQUA, 2.4)
    ax.line(vs, d_wet, RED, 2.4)

    fig.legend(ax.x + 12, ax.y + 24, [
        (RED, "Sàn ướt / ngoài trời (a = 1.0 m/s²)"),
        (AQUA, "Sàn kho khô (a = 2.0 m/s²)"),
    ], gap=16)

    fig.text(ax.px(1.5), ax.py(1.85), "Ở 1.5 m/s: khô 1.24 m vs ướt 1.80 m", 9.8, INK, "middle")
    save("m05-01-dynamic-ttc-stopping.svg", fig)


def fig_02_elevation_traversability() -> None:
    """5.2, 5.4 & 5.5: Bản đồ độ cao 2.5D -> Đặc trưng địa hình -> Costmap 0..254."""
    fig = Fig(860, 325, "Biểu diễn địa hình 2.5D (Elevation Map) sang Lớp Chi phí Traversability trong Nav2")
    fig.text(430, 24, "Từ Đám mây điểm 3D đến Costmap 2D: Chiết xuất Độ dốc, Bậc thềm & Độ gồ ghề theo Hồ sơ Xe", 14, INK, "middle", bold=True)

    # Top: 1D terrain cross-section profile
    fig.text(30, 52, "1. Mặt cắt địa hình thực tế (2.5D Elevation Map z(x, y))", 12, BLUE, bold=True)
    fig.rect(30, 62, 800, 102, fill="#fafafa", c=AXIS, sw=1, r=6)

    # Terrain segments: flat -> gentle slope 8 deg -> rough gravel -> high step 20cm -> cliff
    pts = [
        (50, 145), (170, 145),          # flat
        (290, 118), (370, 118),         # 8-deg ramp
        (395, 112), (420, 124), (445, 110), (470, 122), (500, 116),  # rough
        (540, 116), (545, 82), (655, 82),  # 20cm step
        (695, 82), (700, 152), (810, 152), # negative dropoff
    ]
    fig.path(pts, INK, 2.5)
    fig.text(110, 134, "Sàn phẳng\n(θ = 0°)", 10, AQUA, "middle", bold=True)
    fig.text(235, 108, "Dốc 8°", 10, BLUE, "middle", bold=True)
    fig.text(445, 98, "Đá dăm gồ ghề\n(σ_z = 4 cm)", 10, ORANGE, "middle", bold=True)
    fig.text(600, 75, "Bậc cao 20 cm", 10, RED, "middle", bold=True)
    fig.text(755, 138, "Hố sụt (Âm)", 10, RED, "middle", bold=True)

    # Bottom: Costmap 0..254 mapping for P-DD vs P-LG
    fig.text(30, 192, "2. Ánh xạ sang Nav2 TraversabilityLayer Cost (0 = tự do, 1..252 = đắt, 254 = CẤM LETHAL)", 12, INK, bold=True)

    # Row 1: P-DD (small wheeled)
    y_dd = 205
    fig.text(30, y_dd + 24, "P-DD (Bánh nhỏ):", 11, INK, bold=True)
    segs_dd = [
        (160, 130, AQUA_L, AQUA, "Cost = 0"),
        (290, 120, ORANGE_L, ORANGE, "Cost = 140"),
        (410, 125, "#fde8e8", RED, "LETHAL (254)"),
        (535, 135, "#fde8e8", RED, "LETHAL (254)"),
        (670, 160, "#fde8e8", RED, "LETHAL (254)"),
    ]
    for x, w, fill, col, lbl in segs_dd:
        fig.rect(x, y_dd + 4, w - 4, 32, fill=fill, c=col, sw=1.3, r=4)
        fig.text(x + (w - 4) / 2, y_dd + 24, lbl, 10, col, "middle", bold=True)

    # Row 2: P-LG (Legged robot)
    y_lg = 255
    fig.text(30, y_lg + 24, "P-LG (Robot 4 chân):", 11, INK, bold=True)
    segs_lg = [
        (160, 130, AQUA_L, AQUA, "Cost = 0"),
        (290, 120, AQUA_L, AQUA, "Cost = 30"),
        (410, 125, BLUE_L, BLUE, "Cost = 70 (gait chậm)"),
        (535, 135, ORANGE_L, ORANGE, "Cost = 180 (leo bậc)"),
        (670, 160, "#fde8e8", RED, "LETHAL (254)"),
    ]
    for x, w, fill, col, lbl in segs_lg:
        fig.rect(x, y_lg + 4, w - 4, 32, fill=fill, c=col, sw=1.3, r=4)
        fig.text(x + (w - 4) / 2, y_lg + 24, lbl, 10, col, "middle", bold=True)

    fig.text(430, 310, "Cùng 1 bản đồ độ cao 2.5D → Trọng số chi phí khác hẳn nhau theo khả năng vượt địa hình của từng Profile!", 10.8, MUTED, "middle", bold=True)
    save("m05-02-elevation-traversability.svg", fig)


def fig_03_negative_obstacle_geometry() -> None:
    """5.3: Hình học phát hiện chướng ngại âm (hố sụt, bóng che, khoảng cách tia)."""
    fig = Fig(860, 330, "Hình học phát hiện chướng ngại âm: Tia chúc xuống, Bóng che và 3 nhãn near/far/missing")
    fig.text(430, 24, "Chướng ngại âm (Hố / Mép cầu thang): Vì sao cảm biến khó thấy & Công thức Bóng che ℓ = D·d / h", 14, INK, "middle", bold=True)

    # Side view scene
    fig.rect(25, 50, 810, 245, fill="#fafafa", c=AXIS, sw=1, r=8)

    # Ground surface y = 210, pit from x=460 to x=640, depth D=65 (y=275)
    gy = 205
    pit_x1, pit_x2, pit_y = 460, 640, 272
    fig.path([(45, gy), (pit_x1, gy), (pit_x1, pit_y), (pit_x2, pit_y), (pit_x2, gy), (815, gy)], INK, 2.5)

    # Shadow region inside pit (from pit_x1 to where ray through edge hits bottom)
    sx, sy = 120, 115  # sensor at height h = 90 px above ground
    # Ray through pit edge (pit_x1, gy) extended to pit_y
    slope = (gy - sy) / (pit_x1 - sx)
    shadow_x = pit_x1 + (pit_y - gy) / slope
    shadow_x_clamped = min(shadow_x, pit_x2)
    fig.path([(pit_x1, gy), (shadow_x_clamped, pit_y), (pit_x1, pit_y)], "none", 0, fill="#e2e5ea", close=True, opacity=0.9)
    fig.text(pit_x1 + 52, pit_y - 12, "Vùng BÓNG CHE (ℓ = D·d/h)", 10, MUTED, "middle", bold=True)

    # Robot + LiDAR sensor
    fig.rect(65, gy - 55, 85, 55, fill=BLUE_L, c=BLUE, sw=1.6, r=6)
    fig.circle(sx, sy, 7, fill=BLUE, c="#fff", w=1.5)
    fig.text(sx, sy - 14, "LiDAR (cao h)", 10.5, BLUE, "middle", bold=True)

    # Height h dimension
    fig.path([(52, sy), (52, gy)], BLUE, 1.3)
    fig.text(46, (sy + gy) / 2 + 4, "h", 11, BLUE, "end", bold=True)

    # Ray 1: hits ground normally before pit
    r1x = 340
    fig.path([(sx, sy), (r1x, gy)], AQUA, 1.8)
    fig.circle(r1x, gy, 4, fill=AQUA, c="#fff")
    fig.text(r1x, gy + 16, "Đất phẳng (r ≈ r_kv)", 10, AQUA, "middle", bold=True)

    # Ray 2: grazes edge and hits far wall of pit -> 'far'
    wall_y = sy + (pit_x2 - sx) * ((gy - sy) / (pit_x1 - sx)) * 1.15
    wall_y = min(wall_y, pit_y - 8)
    # Actually compute ray passing slightly past pit_x1: hits far wall at pit_x2
    # Ray angle slightly steeper than edge ray so it hits bottom/far wall:
    fig.path([(sx, sy), (pit_x1, gy)], ORANGE, 1.6, dash="4 3")
    fig.path([(sx, sy), (pit_x2, gy + 36)], RED, 2.0)
    fig.circle(pit_x2, gy + 36, 4.5, fill=RED, c="#fff")
    fig.text(pit_x2 + 8, gy + 40, "r > r_kv + tol → 'far'\n(Chạm vách xa/đáy hố)", 10, RED, bold=True)

    # Ray 3: shallow ray misses pit / max_range -> 'missing'
    fig.path([(sx, sy), (790, gy - 12)], "#6c5ce7", 1.5, dash="5 4")
    fig.text(725, gy - 22, "Tia nông → 'missing'", 10, "#6c5ce7", "middle", bold=True)

    # Distance d to edge
    fig.arrow(sx, gy + 34, pit_x1, gy + 34, INK, 1.4, head=6)
    fig.arrow(pit_x1, gy + 34, sx, gy + 34, INK, 1.4, head=6)
    fig.text((sx + pit_x1) / 2, gy + 50, "Khoảng cách đến mép d  (yêu cầu d_det > d_stop)", 10.5, INK, "middle", bold=True)

    # Depth D
    fig.path([(pit_x1 - 12, gy), (pit_x1 - 12, pit_y)], RED, 1.3)
    fig.text(pit_x1 - 18, (gy + pit_y) / 2 + 4, "D", 11, RED, "end", bold=True)

    # Bottom note
    fig.text(430, 314, "Khoảng cách giữa 2 tia kề Δx ≈ (x² + h²)/h · Δα tăng theo bình phương khoảng cách → Hố hẹp dễ lọt giữa 2 tia!", 10.8, RED, "middle", bold=True)
    save("m05-03-negative-obstacle-geometry.svg", fig)


def fig_04_outdoor_corridor_geofence() -> None:
    """5.6: Tuyến waypoint ENU ngoài trời, hành lang τ, Geofence co biên & vùng mất RTK."""
    fig = Fig(860, 315, "Điều hướng ngoài trời: Hành lang tuyến τ, Geofence co biên và vùng mất RTK")
    fig.text(430, 24, "Điều hướng Ngoài trời: Bám hành lang τ trong Geofence co biên & Dừng đúng Ngân sách Trôi", 14, INK, "middle", bold=True)

    fig.rect(25, 50, 810, 240, fill="#f7faf7", c=AXIS, sw=1, r=8)

    # Outer Geofence boundary (physical fence / road curb)
    fig.rect(50, 72, 760, 196, fill="none", c=RED, sw=2.0, r=10)
    fig.text(65, 90, "Hàng rào Geofence thực (Vùng cấm ra ngoài)", 10.5, RED, bold=True)

    # Shrunk Geofence (margin = sigma*k + d_stop)
    fig.rect(76, 98, 708, 144, fill="#fff", c=ORANGE, sw=1.5, r=8)
    fig.text(770, 114, "Geofence co biên (trừ σ·k + d_stop)", 10, ORANGE, "end", bold=True)

    # Canopy / GNSS outage zone in the middle
    fig.rect(340, 102, 220, 136, fill="#eceff4", c=MUTED, sw=1.2, r=6)
    fig.text(450, 120, "Tán cây / Mái che (G2/G3 Mất RTK)", 10.5, MUTED, "middle", bold=True)
    fig.text(450, 228, "Đi mù bằng LIO/Odom (theo dõi d ≤ 0.9·D)", 9.8, ORANGE, "middle", bold=True)

    # Route corridor (width 2*tau)
    fig.rect(110, 148, 630, 56, fill="#e8f5ff", c=BLUE, sw=1.0, r=4)
    # Centerline waypoints
    wps = [(130, 176), (310, 176), (570, 176), (720, 176)]
    fig.path(wps, BLUE, 2.2, dash="6 4")
    for idx, (wx, wy) in enumerate(wps):
        fig.circle(wx, wy, 5.5, fill=BLUE, c="#fff", w=1.5)
        fig.text(wx, wy - 12, f"WP{idx+1}", 10, BLUE, "middle", bold=True)

    # Robot actual trajectory slightly drifting inside corridor during outage
    fig.path([(130, 176), (250, 174), (340, 176), (430, 165), (520, 158), (570, 174), (720, 176)], AQUA, 2.6)
    fig.text(220, 198, "Hành lang tuyến (±τ)", 10, BLUE, "middle")
    fig.text(450, 152, "e_ngang ≤ τ", 10, AQUA, "middle", bold=True)

    fig.text(430, 304, "Nếu quãng mù d chạm 0.9·D mà chưa thoát mái che → Robot chủ động DỪNG AN TOÀN thay vì lao ra khỏi hành lang!", 10.8, INK, "middle", bold=True)
    save("m05-04-outdoor-corridor-geofence.svg", fig)


def fig_05_mission_state_machine() -> None:
    """5.7: Máy trạng thái Thực thi Nhiệm vụ bền vững (Checkpoint chống mất điện)."""
    fig = Fig(860, 310, "Máy trạng thái Bộ thực thi Nhiệm vụ bền vững (Mission Execution Engine)")
    fig.text(430, 24, "Bộ thực thi Nhiệm vụ: Máy trạng thái Tất định & Lưu bền Checkpoint chống sập nguồn", 14.2, INK, "middle", bold=True)

    fig.rect(25, 50, 810, 225, fill="#fafafa", c=AXIS, sw=1, r=8)

    # States
    fig.box(105, 130, 110, 48, "IDLE|Chờ nhiệm vụ", fill=GRAY_L, c=MUTED, size=11)
    fig.box(265, 130, 125, 48, "VALIDATING|Pre-flight Check", fill=BLUE_L, c=BLUE, size=10.5)
    fig.box(445, 130, 135, 54, "RUNNING|Bám WP[i] (Lặp)", fill=AQUA_L, c=AQUA, size=11)
    fig.box(445, 228, 135, 44, "PAUSED|Giữ vị trí an toàn", fill="#fff3cd", c=YELLOW, size=10.5)
    fig.box(645, 100, 135, 46, "RTH / DOCK|Pin yếu / Hoàn tất", fill=ORANGE_L, c=ORANGE, size=10.5)
    fig.box(645, 210, 135, 48, "FAULT / SAFE|Mất định vị / Hết D", fill="#fde8e8", c=RED, size=10.5)

    # Transitions
    fig.arrow(162, 130, 200, 130, INK, 1.8)
    fig.arrow(330, 130, 375, 130, AQUA, 1.8)
    fig.text(352, 118, "OK", 10, AQUA, "middle", bold=True)

    # Pause <-> Resume
    fig.arrow(425, 158, 425, 204, ORANGE, 1.6)
    fig.text(390, 185, "Pause", 9.8, ORANGE, "middle")
    fig.arrow(465, 204, 465, 158, AQUA, 1.6)
    fig.text(505, 185, "Resume", 9.8, AQUA, "middle")

    # Running -> RTH
    fig.arrow(514, 116, 575, 104, ORANGE, 1.8)
    fig.text(548, 96, "SOC < ngưỡng", 9.5, ORANGE, "middle", bold=True)

    # Running -> Fault
    fig.arrow(514, 146, 575, 198, RED, 1.8)
    fig.text(566, 165, "Lỗi nặng", 9.5, RED, "middle", bold=True)

    # Persistent checkpoint callout
    fig.box(170, 228, 225, 46, "Lưu bền đĩa (SQLite / JSON):|mission_id, wp_idx, loop_cnt", fill="#eef5ff", c=BLUE, size=10.2)
    fig.arrow(285, 228, 375, 148, BLUE, 1.5, dash="4 3")
    fig.text(285, 195, "Khôi phục sau reboot", 9.5, BLUE, "middle", bold=True)

    fig.text(430, 294, "Mọi chuyển trạng thái đều tất định, ghi log kèm lý do và cho phép hủy (Cancel) hoặc quay về (RTH) an toàn ở mọi lúc.", 10.8, MUTED, "middle", bold=True)
    save("m05-05-mission-state-machine.svg", fig)


def main() -> None:
    fig_01_dynamic_ttc_stopping()
    fig_02_elevation_traversability()
    fig_03_negative_obstacle_geometry()
    fig_04_outdoor_corridor_geofence()
    fig_05_mission_state_machine()


if __name__ == "__main__":
    main()

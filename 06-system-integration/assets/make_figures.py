"""Sinh 6 hình minh họa SVG trực quan cho học phần M06 (Tích hợp Hệ thống).

Chạy từ thư mục gốc repo:
    python slam-nav2-master-curriculum/06-system-integration/assets/make_figures.py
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
    GRID,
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


def fig_01_thermal_budget() -> None:
    """6.1: Ngâm tải nhiệt (thermal throttling) & Ngân sách CPU/RAM dự phòng 25%."""
    fig = Fig(860, 330, "Ngâm tải nhiệt (Thermal Throttling) và Ngân sách Tính toán trên Jetson Orin")
    fig.text(430, 24, "Thực tế hiện trường: Ngâm tải nhiệt 60 phút và Ngân sách CPU dự phòng ≥ 25%", 15, INK, "middle", bold=True)

    # Left panel: Thermal soak & throttling curve
    ax = fig.axes(
        60, 58, 360, 215,
        xlim=(0, 60), ylim=(40, 105),
        title="Nhiệt độ SoC & độ trễ Nav2 theo thời gian ngâm tải",
        xlabel="Thời gian chạy liên tục (phút)",
        ylabel="Nhiệt độ SoC (°C)",
        xticks=(0, 15, 30, 45, 60),
        yticks=(40, 60, 80, 95, 105),
    )
    ts = linspace(0, 60, 120)
    # Without proper cooling: hits 95C at t=22 min -> throttling
    temp_bad = [45 + 53 * (1 - math.exp(-t / 11.0)) for t in ts]
    # With proper airflow + 75% CPU cap: stabilizes around 74C
    temp_ok = [45 + 29 * (1 - math.exp(-t / 12.0)) for t in ts]

    # Danger zone above 95C
    y95 = ax.py(95)
    fig.rect(ax.x, ax.y, ax.w, y95 - ax.y, fill="#fde8e8", c="none")
    fig.path([(ax.x, y95), (ax.x + ax.w, y95)], RED, 1.5, dash="5 4")
    fig.text(ax.x + 8, y95 - 6, "Ngưỡng bóp xung nhiệt (~95 °C): CPU tụt từ 2.0 → 1.1 GHz", 10.5, RED, bold=True)

    ax.line(ts, temp_bad, RED, 2.4)
    ax.line(ts, temp_ok, AQUA, 2.4)

    # Mark throttling onset
    tx = ax.px(25)
    ty = ax.py(92.5)
    fig.circle(tx, ty, 4.5, fill=RED, c="#fff", w=1.5)
    fig.text(tx + 8, ty + 14, "Độ trễ MPPI tăng vọt", 11, RED, bold=True)
    fig.text(tx + 8, ty + 28, "32 ms → 78 ms (rớt chu kỳ!)", 10.5, MUTED)

    fig.legend(ax.x + 12, ax.y + ax.h - 38, [
        (RED, "Tải 95% CPU + hộp kín (quá nhiệt)"),
        (AQUA, "Tải ≤ 72% CPU + tản nhiệt chủ động"),
    ], gap=16)

    # Right panel: Compute budget stacked bars (8 cores = 800% or normalized 100%)
    rx, ry, rw, rh = 475, 58, 355, 215
    fig.text(rx + rw / 2, ry - 12, "Phân bổ Ngân sách CPU (8 nhân = 100%, chừa ≥ 25% dự phòng)", 12.5, INK, "middle", bold=True)
    fig.rect(rx, ry, rw, rh, fill="#fafafa", c=AXIS, sw=1.0, r=6)

    items = [
        ("LiDAR + Deskew + LIO (FAST-LIO2)", 22, BLUE),
        ("Địa hình 2.5D + Chướng ngại âm", 15, AQUA),
        ("Nav2 (MPPI + Costmap + CM)", 20, ORANGE),
        ("EKF + GNSS + Adapter + Mission", 8, "#7c5ce6"),
        ("MCAP Recorder + Diagnostics", 7, YELLOW),
        ("DỰ PHÒNG AN TOÀN (Headroom)", 28, "#d9f2e6"),
    ]
    bar_x = rx + 20
    bar_w = rw - 40
    cur_y = ry + 18
    for label, pct, col in items:
        h = 24
        w = bar_w * (pct / 100.0)
        fig.rect(bar_x, cur_y, bar_w, h, fill=GRAY_L, c="none", r=4)
        stroke = AQUA if "DỰ PHÒNG" in label else "none"
        fig.rect(bar_x, cur_y, w, h, fill=col, c=stroke, sw=1.2, r=4)
        txt_col = INK if "DỰ PHÒNG" in label else INK
        fig.text(bar_x + 8, cur_y + 16, f"{label}", 11, txt_col, bold=("DỰ PHÒNG" in label))
        fig.text(bar_x + bar_w - 6, cur_y + 16, f"{pct}%", 11.5, INK, "end", bold=True)
        cur_y += 31

    # 75% threshold line
    x75 = bar_x + bar_w * 0.75
    fig.path([(x75, ry + 12), (x75, ry + rh - 8)], RED, 1.4, dash="4 3")
    fig.text(x75, ry + rh + 14, "Trần tải tối đa (75%)", 10.5, RED, "middle", bold=True)

    save("m06-01-thermal-budget.svg", fig)


def fig_02_executor_latency() -> None:
    """6.2: SingleThreaded starvation vs MultiThreaded + Zero-Copy & Photon-to-Wheel latency."""
    fig = Fig(860, 355, "Bẫy đói tài nguyên Executor và Ngân sách độ trễ toàn trình Photon-to-Wheel")
    fig.text(430, 24, "Tối ưu ROS 2: Tránh nghẽn Executor & Loại bỏ sao chép PointCloud2 (Intra-process)", 15, INK, "middle", bold=True)

    # Top half: SingleThreadedExecutor vs MultiThreadedExecutor timeline
    fig.text(30, 56, "1. Bẫy đói tài nguyên của SingleThreadedExecutor (1 luồng chung)", 12.5, RED, bold=True)
    y1 = 68
    fig.rect(30, y1, 800, 44, fill="#fff8f8", c=AXIS, sw=1, r=5)
    # Long PCL callback blocking cmd_vel / watchdog
    fig.rect(40, y1 + 8, 290, 28, fill=ORANGE_L, c=ORANGE, sw=1.3, r=4)
    fig.text(185, y1 + 26, "Callback PointCloud2 nặng (85 ms) — CHIẾM LUỒNG", 11, INK, "middle", bold=True)
    fig.rect(334, y1 + 8, 95, 28, fill="#fde8e8", c=RED, sw=1.3, r=4)
    fig.text(381, y1 + 26, "Timer 50Hz TRỄ!", 10.5, RED, "middle", bold=True)
    fig.rect(433, y1 + 8, 260, 28, fill=ORANGE_L, c=ORANGE, sw=1.3, r=4)
    fig.text(563, y1 + 26, "Callback PointCloud2 kế tiếp (80 ms)", 11, INK, "middle")
    fig.rect(697, y1 + 8, 125, 28, fill="#fde8e8", c=RED, sw=1.3, r=4)
    fig.text(759, y1 + 26, "Watchdog NGẮT!", 10.5, RED, "middle", bold=True)

    fig.text(30, 134, "2. MultiThreadedExecutor + CallbackGroup tách biệt + ComposableNode Zero-Copy", 12.5, AQUA, bold=True)
    y2 = 146
    fig.rect(30, y2, 800, 68, fill="#f5fcfa", c=AXIS, sw=1, r=5)
    fig.text(42, y2 + 23, "Luồng A (Control 50Hz):", 11, INK, bold=True)
    for i in range(6):
        bx = 195 + i * 102
        fig.rect(bx, y2 + 8, 42, 22, fill=AQUA_L, c=AQUA, sw=1.2, r=3)
        fig.text(bx + 21, y2 + 23, "20ms", 10, INK, "middle")
    fig.text(42, y2 + 53, "Luồng B (PCL Zero-Copy):", 11, INK, bold=True)
    fig.rect(195, y2 + 38, 180, 22, fill=BLUE_L, c=BLUE, sw=1.2, r=3)
    fig.text(285, y2 + 53, "UniquePtr (không copy 15 MB)", 10.5, INK, "middle")
    fig.rect(430, y2 + 38, 180, 22, fill=BLUE_L, c=BLUE, sw=1.2, r=3)
    fig.text(520, y2 + 53, "UniquePtr (độ trễ < 1 ms)", 10.5, INK, "middle")

    # Bottom half: Photon-to-Wheel End-to-End Latency Budget
    fig.text(30, 240, "3. Ngân sách độ trễ toàn trình (Photon-to-Wheel): Tổng mục tiêu ≤ 120 ms ở v = 1.5 m/s (quãng mù 18 cm)", 12.5, INK, bold=True)
    stages = [
        ("Cảm biến\nquét 10Hz", "50 ms", 210, BLUE_L, BLUE),
        ("Driver + PTP\n+ Deskew", "12 ms", 105, AQUA_L, AQUA),
        ("Costmap /\n2.5D Grid", "18 ms", 125, "#e8e3ff", "#6c5ce7"),
        ("Nav2 MPPI\n+ CM", "22 ms", 135, ORANGE_L, ORANGE),
        ("Adapter +\nCAN/Động cơ", "15 ms", 115, "#fff3cd", YELLOW),
    ]
    cx = 30
    cy = 258
    for name, ms, w, fill, col in stages:
        fig.rect(cx, cy, w, 58, fill=fill, c=col, sw=1.5, r=6)
        l1, l2 = name.split("\n")
        fig.text(cx + w / 2, cy + 20, l1, 11, INK, "middle", bold=True)
        fig.text(cx + w / 2, cy + 35, l2, 10.5, MUTED, "middle")
        fig.text(cx + w / 2, cy + 51, ms, 11.5, col, "middle", bold=True)
        if cx + w < 800:
            fig.arrow(cx + w + 2, cy + 29, cx + w + 22, cy + 29, INK, 1.6, head=6)
        cx += w + 24

    fig.text(430, 338, "Tổng độ trễ thực đo = 50 + 12 + 18 + 22 + 15 = 117 ms  →  Đưa thẳng vào công thức quãng dừng d_stop (Mạch T1)", 11.5, INK, "middle", bold=True)
    save("m06-02-executor-latency.svg", fig)


def fig_03_ptp_clock_sync() -> None:
    """6.3: Kiến trúc đồng bộ thời gian PTP + chrony và tác hại bước nhảy lùi đồng hồ."""
    fig = Fig(860, 330, "Đồng bộ thời gian PTP (ptp4l + phc2sys) và lỗi nhảy ngược đồng hồ trên TF2")
    fig.text(430, 24, "Đồng bộ đồng hồ toàn hệ thống: Tại sao tuyệt đối cấm nhảy lùi đồng hồ khi ROS 2 đang chạy?", 14.5, INK, "middle", bold=True)

    # Left: PTP hardware sync architecture
    fig.text(220, 52, "A. Kiến trúc Đồng bộ Phần cứng (PTP + chrony)", 12.5, BLUE, "middle", bold=True)
    fig.rect(25, 62, 395, 248, fill="#fafafa", c=AXIS, sw=1, r=6)

    fig.box(120, 108, 155, 48, "GNSS / NTP|PPS + NMEA", fill=AQUA_L, c=AQUA, size=11.5)
    fig.box(315, 108, 155, 48, "Đồng hồ hệ thống|Linux CLOCK_REALTIME", fill=BLUE_L, c=BLUE, size=11.5)
    fig.arrow(198, 108, 236, 108, INK, 1.6)
    fig.text(217, 98, "chrony", 10, MUTED, "middle")

    fig.box(315, 190, 155, 48, "NIC Hardware Clock|PHC (/dev/ptp0)", fill="#e8e3ff", c="#6c5ce7", size=11.5)
    fig.arrow(315, 132, 315, 165, INK, 1.6)
    fig.text(365, 152, "phc2sys", 10.5, "#6c5ce7", "middle", bold=True)

    fig.box(120, 190, 155, 48, "LiDAR 3D / Camera|Ethernet (PTP Slave)", fill=ORANGE_L, c=ORANGE, size=11.5)
    fig.arrow(236, 190, 198, 190, INK, 1.6)
    fig.text(217, 180, "ptp4l", 10.5, ORANGE, "middle", bold=True)

    fig.rect(42, 242, 360, 54, fill="#fff", c=AQUA, sw=1.2, r=5)
    fig.text(222, 261, "Độ lệch LiDAR ↔ Host: < 50 µs (thay vì 10–30 ms)", 11.5, INK, "middle", bold=True)
    fig.text(222, 281, "chrony chỉ SLEW (bẻ tốc độ ±500 ppm), cấm STEP sau boot", 10.5, MUTED, "middle")

    # Right: Backward clock jump breaking TF2 buffer
    ax = fig.axes(
        485, 72, 345, 200,
        xlim=(0, 10), ylim=(9.5, 16.5),
        title="B. Thảm họa khi NTP nhảy lùi đồng hồ −2.0 s lúc đang chạy",
        xlabel="Thời gian thực vật lý (s)",
        ylabel="Nhãn thời gian ROS (s)",
        xticks=(0, 2, 4, 6, 8, 10),
        yticks=(10, 12, 14, 16),
    )
    # Normal slew line (ideal)
    ax.line([0, 10], [10, 16], AQUA, 2.0, dash="5 4")
    # Step jump at t=5
    ax.line([0, 5], [10, 13], BLUE, 2.5)
    ax.line([5, 5], [13, 11], RED, 2.2, dash="3 3")
    ax.line([5, 10], [11, 14], RED, 2.5)

    p5x, p5y = ax.px(5), ax.py(11)
    fig.circle(p5x, p5y, 4.5, fill=RED, c="#fff", w=1.5)
    fig.text(p5x + 8, p5y + 14, "STEP −2.0 s!", 11, RED, bold=True)
    fig.text(p5x + 8, p5y + 28, "TF2 ExtrapolationException", 10, RED)
    fig.text(p5x + 8, p5y + 41, "Watchdog tưởng treo → Phanh gấp!", 10, MUTED)

    fig.legend(ax.x + 10, ax.y + 20, [
        (AQUA, "Slew mượt (an toàn cho TF2 & timer)"),
        (RED, "Step nhảy lùi (vỡ TF2 & LIO deskew)"),
    ], gap=16)

    save("m06-03-ptp-clock-sync.svg", fig)


def fig_04_process_isolation_recorder() -> None:
    """6.4: Cô lập tiến trình (Safety vs SLAM) và Hộp đen Flight Recorder MCAP."""
    fig = Fig(860, 345, "Cô lập tiến trình an toàn và Hộp đen Flight Recorder MCAP xoay vòng")
    fig.text(430, 24, "Kiến trúc chịu lỗi: Tách tiến trình An toàn & Hộp đen MCAP ghi theo sự kiện (±30 s)", 14.5, INK, "middle", bold=True)

    # Top: Process isolation
    fig.rect(25, 48, 385, 145, fill="#fff8f8", c=RED, sw=1.5, r=8)
    fig.text(217, 68, "Tiến trình A: SLAM / Nhận thức 3D (Rủi ro cao)", 12, RED, "middle", bold=True)
    fig.box(120, 115, 160, 48, "FAST-LIO2 / PCL|Elevation Map 2.5D", fill=ORANGE_L, c=ORANGE, size=11)
    fig.box(305, 115, 160, 48, "Nếu Segfault / OOM|Kernel kill tiến trình A", fill="#fde8e8", c=RED, size=11)
    fig.text(217, 175, "cgroups: giới hạn RAM (OOMScoreAdjust=+500)", 10.5, MUTED, "middle")

    fig.rect(450, 48, 385, 145, fill="#f2fbf7", c=AQUA, sw=1.5, r=8)
    fig.text(642, 68, "Tiến trình B: An toàn & Chuyển động (Ưu tiên RT)", 12, AQUA, "middle", bold=True)
    fig.box(550, 115, 165, 48, "Motion Command Adapter|Watchdog 150 ms", fill=AQUA_L, c=AQUA, size=11)
    fig.box(735, 115, 165, 48, "Health / Diagnostics|Phanh êm về v = 0", fill=BLUE_L, c=BLUE, size=11)
    fig.text(642, 175, "SCHED_FIFO / OOMScoreAdjust=-500 (KHÔNG bị kéo chết cùng A)", 10.5, AQUA, "middle", bold=True)

    fig.arrow(410, 115, 448, 115, INK, 1.8, dash="4 3")
    fig.text(430, 102, "Mất /odom", 9.5, RED, "middle", bold=True)

    # Bottom: Flight Recorder Ring Buffer
    fig.text(30, 222, "Hộp đen Flight Recorder (MCAP): Ghi nền nhẹ 24/7 + Đóng băng dữ liệu nặng ±30 s quanh sự kiện", 12, INK, bold=True)
    bx, by, bw, bh = 30, 236, 800, 92
    fig.rect(bx, by, bw, bh, fill="#fafafa", c=AXIS, sw=1, r=6)

    # Continuous lightweight bar
    fig.rect(bx + 15, by + 14, 770, 24, fill=BLUE_L, c=BLUE, sw=1.2, r=4)
    fig.text(bx + 400, by + 30, "Luồng nhẹ liên tục (~2 MB/phút): /tf, /odom, /cmd_vel, /diagnostics, /gnss  [Tự xóa vòng tròn khi đĩa > 70%]", 10.5, INK, "middle")

    # Ring buffer + event trigger
    fig.rect(bx + 15, by + 48, 220, 28, fill=GRAY_L, c=AXIS, sw=1, r=4)
    fig.text(bx + 125, by + 66, "Dữ liệu thô cũ (tự ghi đè trong RAM)", 10, MUTED, "middle")

    fig.rect(bx + 240, by + 48, 210, 28, fill=ORANGE_L, c=ORANGE, sw=1.5, r=4)
    fig.text(bx + 345, by + 66, "Pre-trigger: −30 s (LiDAR 3D / Ảnh)", 10.5, INK, "middle", bold=True)

    fig.rect(bx + 455, by + 48, 210, 28, fill="#fde8e8", c=RED, sw=1.5, r=4)
    fig.text(bx + 560, by + 66, "Post-trigger: +30 s → Đóng gói MCAP", 10.5, RED, "middle", bold=True)

    # Event marker
    ex = bx + 452
    fig.path([(ex, by + 38), (ex, by + 84)], RED, 2.2)
    fig.circle(ex, by + 42, 5, fill=RED, c="#fff", w=1.5)
    fig.text(ex + 125, by + 89, "Sự kiện: E-stop / CollisionMonitor / Lỗi", 10.5, RED, "middle", bold=True)

    save("m06-04-process-isolation-recorder.svg", fig)


def fig_05_fault_injection_timeline() -> None:
    """6.5: Dòng thời gian tiêm lỗi (Fault Injection) & đối chiếu quãng dừng d_stop."""
    fig = Fig(860, 315, "Dòng thời gian kiểm chứng Tiêm lỗi (Fault Injection) và Quãng dừng an toàn")
    fig.text(430, 24, "Kịch bản Tiêm lỗi: Từ lúc rút cáp LiDAR / kill -9 đến khi robot dừng hẳn an toàn", 14.5, INK, "middle", bold=True)

    ax = fig.axes(
        65, 60, 750, 190,
        xlim=(0, 2.0), ylim=(0, 1.8),
        title="Vận tốc thực tế của robot v(t) khi tiêm lỗi ở t = 0.40 s (v₀ = 1.5 m/s, a_phanh = 2.0 m/s²)",
        xlabel="Thời gian t (s)",
        ylabel="Vận tốc v (m/s)",
        xticks=(0, 0.4, 0.55, 0.65, 1.4, 2.0),
        yticks=(0, 0.5, 1.0, 1.5),
    )

    # Phase shaded regions
    x04 = ax.px(0.4)
    x055 = ax.px(0.55)
    x065 = ax.px(0.65)
    x14 = ax.px(1.4)
    fig.rect(x04, ax.y, x055 - x04, ax.h, fill="#fff3cd", c="none")
    fig.rect(x055, ax.y, x065 - x055, ax.h, fill=ORANGE_L, c="none")
    fig.rect(x065, ax.y, x14 - x065, ax.h, fill="#fde8e8", c="none")
    fig.rect(x14, ax.y, ax.x + ax.w - x14, ax.h, fill="#e8f8f0", c="none")

    # Velocity curve
    ax.line([0.0, 0.4, 0.55, 0.65, 1.4, 2.0], [1.5, 1.5, 1.5, 1.5, 0.0, 0.0], BLUE, 3.0)

    # Vertical markers
    for t_val, col in [(0.4, RED), (0.55, ORANGE), (0.65, "#6c5ce7"), (1.4, AQUA)]:
        px = ax.px(t_val)
        fig.path([(px, ax.y), (px, ax.y + ax.h)], col, 1.4, dash="4 3")

    # Labels
    fig.text(x04 - 6, ax.y + 22, "t = 0.40 s: Tiêm lỗi", 11, RED, "end", bold=True)
    fig.text(x04 - 6, ax.y + 37, "(rút LiDAR / kill -9)", 10, MUTED, "end")

    fig.text((x04 + x055) / 2, ax.y + 82, "Phát hiện\n150 ms", 10, INK, "middle", bold=True)
    fig.text((x055 + x065) / 2, ax.y + 115, "Độ trễ\nphanh\n100 ms", 9.5, INK, "middle")
    fig.text((x065 + x14) / 2, ax.y + 55, "Giảm tốc vật lý: 0.75 s\n(v²/2a = 0.56 m)", 11, RED, "middle", bold=True)
    fig.text((x14 + ax.x + ax.w) / 2, ax.y + 95, "TRẠNG THÁI AN TOÀN\n(v = 0, đóng phanh,\nlưu hộp đen MCAP)", 11, AQUA, "middle", bold=True)

    fig.text(430, 294, "Tổng quãng dừng đo được: d_stop = 1.5 × (0.15 + 0.10) + 1.5² / (2 × 2.0) = 0.375 + 0.563 = 0.94 m  ≤  Ngưỡng Hazard Log", 11.5, INK, "middle", bold=True)
    save("m06-05-fault-injection-timeline.svg", fig)


def fig_06_ci_regression_gate() -> None:
    """6.6: Cổng kiểm thử hồi quy Rosbag trên CI (ATE RMSE qua các Pull Request)."""
    fig = Fig(860, 315, "Cổng kiểm thử hồi quy định lượng bằng Rosbag trên CI")
    fig.text(430, 24, "Cổng CI Rosbag Regression: Chặn tự động mọi Pull Request làm xấu sai số ATE quá +5%", 14.5, INK, "middle", bold=True)

    ax = fig.axes(
        70, 58, 490, 200,
        xlim=(0.5, 6.5), ylim=(0.0, 0.24),
        title="ATE RMSE (m) đo tự động trên bag chuẩn MCAP qua các Pull Request",
        xlabel="Pull Request (PR)",
        ylabel="ATE RMSE (m)",
        xticks=(1, 2, 3, 4, 5, 6),
        yticks=(0.0, 0.05, 0.10, 0.15, 0.20),
        xfmt=lambda v: f"PR #{int(v)}",
    )
    baseline = 0.120
    limit = baseline * 1.05  # 0.126

    # Baseline and +5% gate
    yb = ax.py(baseline)
    yl = ax.py(limit)
    fig.rect(ax.x, ax.y, ax.w, yl - ax.y, fill="#fde8e8", c="none")
    fig.path([(ax.x, yb), (ax.x + ax.w, yb)], BLUE, 1.5, dash="5 4")
    fig.path([(ax.x, yl), (ax.x + ax.w, yl)], RED, 1.8, dash="4 3")
    fig.text(ax.x + 8, yl - 7, "Ngưỡng chặn CI (+5%): 0.126 m", 10.5, RED, bold=True)
    fig.text(ax.x + 8, yb + 13, "Baseline v0.9: 0.120 m", 10, BLUE)

    prs = [
        (1, 0.119, AQUA, "PASS"),
        (2, 0.122, AQUA, "PASS"),
        (3, 0.116, AQUA, "PASS"),
        (4, 0.178, RED, "FAIL (+48%)"),
        (5, 0.114, AQUA, "PASS"),
        (6, 0.112, AQUA, "PASS"),
    ]
    pts = [(ax.px(x), ax.py(y)) for x, y, _, _ in prs]
    fig.path(pts, AXIS, 1.6)
    for x, y, col, lbl in prs:
        px, py = ax.px(x), ax.py(y)
        fig.circle(px, py, 6, fill=col, c="#fff", w=1.5)
        dy = -12 if col == RED else 16
        fig.text(px, py + dy, lbl, 10, col, "middle", bold=(col == RED))

    # Right summary card
    cx, cy, cw, ch = 590, 58, 245, 200
    fig.rect(cx, cy, cw, ch, fill="#fafafa", c=AXIS, sw=1, r=6)
    fig.text(cx + cw / 2, cy + 24, "PR #4 bị chặn vì sao?", 12, RED, "middle", bold=True)
    notes = [
        "• Đổi tham số voxel_size",
        "  từ 0.2 m → 0.5 m để giảm CPU.",
        "• Unit test (gtest) vẫn PASS!",
        "• Nhưng chạy lại bag hành lang",
        "  MCAP làm ATE tăng 0.12 → 0.178 m.",
        "• CI tự động đánh TRƯỢT build,",
        "  ngăn lỗi tràn ra robot thật.",
    ]
    for i, line in enumerate(notes):
        fig.text(cx + 14, cy + 50 + i * 20, line, 10.8, INK)

    save("m06-06-ci-regression-gate.svg", fig)


def main() -> None:
    fig_01_thermal_budget()
    fig_02_executor_latency()
    fig_03_ptp_clock_sync()
    fig_04_process_isolation_recorder()
    fig_05_fault_injection_timeline()
    fig_06_ci_regression_gate()


if __name__ == "__main__":
    main()

"""Sinh 4 hình minh họa SVG trực quan cho học phần M07 (Phát triển Sản phẩm).

Chạy từ thư mục gốc repo:
    python slam-nav2-master-curriculum/07-product-development/assets/make_figures.py
"""

from __future__ import annotations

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


def fig_01_config_hierarchy() -> None:
    """7.1: Phân cấp cấu hình 3 tầng & Hợp đồng profile.yaml đa nền tảng."""
    fig = Fig(860, 330, "Phân cấp cấu hình 3 tầng và Hợp đồng profile.yaml đa nền tảng")
    fig.text(430, 24, "Kiến trúc Sản phẩm Đa nền tảng: 1 Kho mã nguồn duy nhất + Cấu hình 3 tầng", 14.5, INK, "middle", bold=True)

    # Left: 3-tier config merge
    fig.text(215, 52, "Phân cấp nạp cấu hình (Ghi đè từ trên xuống)", 12, BLUE, "middle", bold=True)
    fig.box(215, 95, 340, 52, "Tầng 1: Model Defaults (theo dòng xe)|URDF, loại planner/controller, giới hạn động học", fill=BLUE_L, c=BLUE, size=11)
    fig.arrow(215, 122, 215, 145, INK, 1.8)
    fig.box(215, 175, 340, 52, "Tầng 2: Site Config (theo nhà máy / bãi chạy)|Bản đồ v2.1, gốc ENU, vùng Keepout & Speed Zone", fill=AQUA_L, c=AQUA, size=11)
    fig.arrow(215, 202, 215, 225, INK, 1.8)
    fig.box(215, 255, 340, 52, "Tầng 3: Unit Calibration (theo từng cá thể xe)|Extrinsic LiDAR-IMU, bán kính bánh, mã băm SHA256", fill=ORANGE_L, c=ORANGE, size=11)

    # Arrow to right
    fig.arrow(388, 175, 452, 175, INK, 2.2)
    fig.text(420, 163, "merge", 10.5, INK, "middle", bold=True)

    # Right: Same codebase driving 2 opposite profiles
    fig.rect(458, 52, 378, 256, fill="#fafafa", c=AXIS, sw=1.2, r=8)
    fig.text(647, 74, "Cùng 1 Mission Engine & Nav2 Stack", 12, INK, "middle", bold=True)

    fig.box(647, 130, 336, 70, "Profile A: P-DD (Xe kho 2 bánh vi sai)|Controller: RPP / MPPI DiffDrive · Xoay tại chỗ: Có|v_max = 1.2 m/s · Adapter: TwistStamped → DiffDrive", fill="#edf5ff", c=BLUE, size=10.5)
    fig.box(647, 228, 336, 70, "Profile B: P-AK (Xe ngoài trời Ackermann)|Planner: Smac Hybrid-A* · Xoay tại chỗ: CẤM (R_min=1.8m)|v_max = 2.5 m/s · Adapter: TwistStamped → (v, steering)", fill="#fff4eb", c=ORANGE, size=10.5)

    fig.text(647, 296, "Không #ifdef chắp vá · Không tách nhánh Git riêng theo từng xe!", 10.5, AQUA, "middle", bold=True)
    save("m07-01-config-hierarchy.svg", fig)


def fig_02_mission_api_gateway() -> None:
    """7.2: Ranh giới mạng DDS nội bộ vs Cổng Mission/Telemetry API qua Wi-Fi."""
    fig = Fig(860, 330, "Cổng giao tiếp Mission & Telemetry API và Kiểm tra tiền khởi hành")
    fig.text(430, 24, "Tách biệt mạng DDS nội bộ khỏi Wi-Fi nhà xưởng bằng Cổng API & Pre-flight Validation", 14.5, INK, "middle", bold=True)

    # Onboard LAN
    fig.rect(25, 54, 275, 250, fill="#f3f8ff", c=BLUE, sw=1.5, r=8)
    fig.text(162, 74, "Mạng nội bộ trên xe (DDS / SHM)", 12, BLUE, "middle", bold=True)
    fig.box(162, 122, 235, 48, "LiDAR 3D + Camera + LIO|150–400 Mbps (KHÔNG ra Wi-Fi!)", fill="#fff", c=BLUE, size=10.5)
    fig.box(162, 190, 235, 48, "Nav2 + Localization + Adapter|/tf, /odom, /diagnostics", fill="#fff", c=BLUE, size=10.5)
    fig.box(162, 258, 235, 48, "Mission Engine (State Machine)|Start / Pause / Resume / RTH", fill=AQUA_L, c=AQUA, size=10.5)

    # API Gateway + Pre-flight Validator
    fig.rect(335, 54, 210, 250, fill="#f5fcfa", c=AQUA, sw=1.8, r=8)
    fig.text(440, 74, "Cổng API (Zenoh / WS / gRPC)", 11.5, AQUA, "middle", bold=True)
    fig.box(440, 125, 180, 56, "Điều tiết Viễn trắc|Pose 5Hz · Map tĩnh|Huy hiệu G0–G3 · Pin SOC", fill="#fff", c=AQUA, size=10.2)
    fig.box(440, 200, 180, 62, "Pre-flight Validator|Chặn điểm ngoài Geofence,|ô Keepout, vượt R_min/dốc", fill=ORANGE_L, c=ORANGE, size=10.2)
    fig.box(440, 270, 180, 38, "Token phân quyền & Heartbeat", fill="#fff3cd", c=YELLOW, size=10)

    # Operator UI over Wi-Fi
    fig.rect(585, 54, 250, 250, fill="#fafafa", c=AXIS, sw=1.5, r=8)
    fig.text(710, 74, "Trạm Điều hành (Wi-Fi / 4G)", 12, INK, "middle", bold=True)
    fig.box(710, 130, 215, 62, "Mission Control UI / Foxglove|Bản đồ · Tư thế · Cảnh báo|Giao nhiệm vụ tuần tra", fill="#fff", c=INK, size=10.5)
    fig.box(710, 222, 215, 62, "Nút 'Dừng' trên UI = Soft Stop|⚠ KHÔNG thay thế nút E-Stop|cơ khí độc lập trên thân xe!", fill="#fde8e8", c=RED, size=10.2)

    # Arrows
    fig.arrow(302, 190, 333, 190, BLUE, 2.0)
    fig.arrow(333, 258, 302, 258, AQUA, 2.0)
    fig.arrow(547, 130, 583, 130, AQUA, 2.0)
    fig.text(565, 118, "< 2 Mbps", 9.5, AQUA, "middle", bold=True)
    fig.arrow(583, 200, 547, 200, ORANGE, 2.0)
    fig.text(565, 216, "JSON/PB", 9.5, ORANGE, "middle", bold=True)

    save("m07-02-mission-api-gateway.svg", fig)


def fig_03_kpi_reliability_dashboard() -> None:
    """7.3: Đồ thị KPI độ tin cậy hiện trường (MDBI & Tỷ lệ hoàn thành qua các bản build)."""
    fig = Fig(860, 315, "Theo dõi KPI độ tin cậy hiện trường trước khi phát hành v1.0.0")
    fig.text(430, 24, "Kỹ thuật Chất lượng: Theo dõi KPI hiện trường (MDBI & Tỷ lệ thành công) tới ngưỡng phát hành v1.0.0", 14, INK, "middle", bold=True)

    # Left: MDBI growth
    ax1 = fig.axes(
        65, 62, 345, 195,
        xlim=(0.5, 4.5), ylim=(0, 600),
        title="MDBI — Quãng đường TB giữa 2 lần can thiệp (m)",
        xlabel="Phiên bản ứng viên (Release Candidate)",
        ylabel="MDBI (mét)",
        xticks=(1, 2, 3, 4),
        yticks=(0, 150, 300, 450, 600),
        xfmt=lambda v: f"RC{int(v)}",
    )
    y_tgt = ax1.py(300)
    fig.path([(ax1.x, y_tgt), (ax1.x + ax1.w, y_tgt)], AQUA, 1.6, dash="5 4")
    fig.text(ax1.x + 8, y_tgt - 8, "Ngưỡng xuất xưởng: ≥ 300 m", 10.5, AQUA, bold=True)

    mdbi = [(1, 85, RED), (2, 190, ORANGE), (3, 340, AQUA), (4, 510, BLUE)]
    for x, val, col in mdbi:
        px = ax1.px(x)
        py = ax1.py(val)
        bw = 42
        fig.rect(px - bw / 2, py, bw, ax1.py(0) - py, fill=col, c="none", r=4)
        fig.text(px, py - 7, f"{val} m", 10.5, col, "middle", bold=True)

    # Right: Release Gate Matrix
    rx, ry, rw, rh = 455, 62, 380, 195
    fig.rect(rx, ry, rw, rh, fill="#fafafa", c=AXIS, sw=1, r=6)
    fig.text(rx + rw / 2, ry + 22, "Bảng Cổng Phát hành v1.0.0 (RC4)", 12, INK, "middle", bold=True)
    rows = [
        ("Tỷ lệ hoàn thành (CAP-003, N=20)", "95% (≥ 90%)", AQUA),
        ("Sai số định vị P95 trong nhà", "0.08 m (≤ 0.15 m)", AQUA),
        ("Phanh giả (False E-stop / 100 m)", "0.0 (≤ 0.2)", AQUA),
        ("MTTR (Thời gian phục hồi TB)", "18 s (≤ 60 s)", AQUA),
        ("Mối nguy Cao chưa xử lý (T1)", "0 (Bắt buộc = 0)", AQUA),
    ]
    for i, (k, v, col) in enumerate(rows):
        yy = ry + 48 + i * 28
        fig.rect(rx + 12, yy - 14, rw - 24, 22, fill="#fff", c="#e6e6e6", sw=1, r=4)
        fig.text(rx + 20, yy + 1, k, 10.5, INK)
        fig.text(rx + rw - 20, yy + 1, f"✓ {v}", 10.5, col, "end", bold=True)

    save("m07-03-kpi-reliability-dashboard.svg", fig)


def fig_04_site_commissioning_flow() -> None:
    """7.4: Quy trình 6 bước Triển khai Khu vực Mới (Site Commissioning Runbook)."""
    fig = Fig(860, 290, "Sổ tay Triển khai Khu vực Mới (Site Commissioning Runbook) — 6 bước chuẩn")
    fig.text(430, 24, "Site Commissioning Runbook: Quy trình 6 bước triển khai robot tại nhà máy khách hàng mới", 14.5, INK, "middle", bold=True)

    steps = [
        ("1. Khảo sát ODD", "Đo cửa hẹp, dốc, mép hố|Chốt gốc tọa độ RTK ENU", BLUE_L, BLUE),
        ("2. Quét bản đồ", "Chạy khép vòng trong/ngoài|Kiểm độ dày tường & khép vòng", AQUA_L, AQUA),
        ("3. Vẽ lớp bản đồ", "Keepout (kính, hố, cấm đi)|Speed Zone (cửa, giao lộ)", "#e8e3ff", "#6c5ce7"),
        ("4. Chướng ngại âm", "Đo tầm nhìn mép bậc/sàn|Khóa v_max theo d_stop", ORANGE_L, ORANGE),
        ("5. Thử tải khô", "Chạy lặp 10 vòng + tiêm mất|GNSS/Wi-Fi, đo P95 & MDBI", "#fff3cd", YELLOW),
        ("6. Ký bàn giao", "Đóng băng Site Config (Git)|Bàn giao Runbook & Đào tạo", "#d9f2e6", AQUA),
    ]

    # 2 rows x 3 columns
    coords = [
        (150, 105), (430, 105), (710, 105),
        (150, 215), (430, 215), (710, 215),
    ]
    for (title, desc, fill, col), (x, y) in zip(steps, coords):
        fig.box(x, y, 230, 74, f"{title}|{desc}", fill=fill, c=col, size=10.8)

    # Row 1 arrows
    fig.arrow(267, 105, 313, 105, INK, 1.8)
    fig.arrow(547, 105, 593, 105, INK, 1.8)
    # Wrap-around arrow from Step 3 down to Step 4
    fig.path([(710, 143), (710, 160), (150, 160), (150, 173)], INK, 1.6)
    fig.arrow(150, 168, 150, 177, INK, 1.8)
    # Row 2 arrows
    fig.arrow(267, 215, 313, 215, INK, 1.8)
    fig.arrow(547, 215, 593, 215, INK, 1.8)

    fig.text(430, 274, "Mục tiêu đánh giá M07: Một kỹ sư khác KHÔNG viết code vẫn triển khai được bản v1.0.0 chỉ dựa vào Runbook này.", 11, MUTED, "middle", bold=True)
    save("m07-04-site-commissioning-flow.svg", fig)


def main() -> None:
    fig_01_config_hierarchy()
    fig_02_mission_api_gateway()
    fig_03_kpi_reliability_dashboard()
    fig_04_site_commissioning_flow()


if __name__ == "__main__":
    main()

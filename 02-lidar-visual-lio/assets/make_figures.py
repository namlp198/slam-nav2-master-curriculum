"""Sinh 3 hình minh họa SVG trực quan cho học phần M02 (LiDAR, Visual SLAM & LIO).

Chạy từ thư mục gốc repo:
    python slam-nav2-master-curriculum/02-lidar-visual-lio/assets/make_figures.py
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


def fig_01_lidar_deskew_motion() -> None:
    """2.1 & 2.2: Méo chuyển động (Motion Distortion) & Khử méo (Deskew) bằng IMU."""
    fig = Fig(860, 315, "Méo chuyển động trên LiDAR quay 10 Hz và Khử méo (Deskew) bằng IMU")
    fig.text(430, 24, "LiDAR quay 10 Hz (100 ms/vòng): Bức tường thẳng bị uốn cong nếu không khử méo (Deskew) bằng IMU", 13.8, INK, "middle", bold=True)

    # Left: Before deskew (distorted wall)
    fig.rect(25, 52, 395, 240, fill="#fff8f8", c=RED, sw=1.3, r=8)
    fig.text(222, 72, "A. Chưa khử méo (Robot quay ω = 1 rad/s trong 100 ms)", 11.2, RED, "middle", bold=True)
    # True straight wall (dashed)
    fig.path([(65, 120), (380, 120)], MUTED, 1.5, dash="5 4")
    fig.text(375, 110, "Tường thẳng thật", 9.8, MUTED, "end")
    # Distorted curved scan points
    pts_bad = [(70 + i * 30, 120 + 0.0028 * (i * 30) ** 1.7) for i in range(10)]
    fig.path(pts_bad, RED, 2.2)
    for x, y in pts_bad:
        fig.circle(x, y, 3.8, fill=RED, c="#fff")
    fig.rect(185, 215, 70, 42, fill=BLUE_L, c=BLUE, sw=1.5, r=6)
    fig.text(220, 240, "Robot", 10.5, BLUE, "middle", bold=True)
    fig.text(222, 278, "Điểm ở r = 10 m lệch r·ω·Δt = 1.0 m → Bản đồ nhòe/tường đôi!", 10, RED, "middle", bold=True)

    # Right: After IMU backward-propagation deskew
    rx, ry, rw, rh = 445, 52, 390, 240
    fig.rect(rx, ry, rw, rh, fill="#f3fcf8", c=AQUA, sw=1.3, r=8)
    fig.text(rx + rw / 2, ry + 20, "B. Sau Deskew bằng IMU: p' = T(t_e)⁻¹ · T(t_i) · p_i", 11.2, AQUA, "middle", bold=True)
    fig.path([(rx + 40, 120), (rx + 350, 120)], AQUA, 2.5)
    for i in range(10):
        fig.circle(rx + 45 + i * 32, 120, 3.8, fill=AQUA, c="#fff")
    fig.text(rx + rw / 2, 148, "Mọi điểm quy về cùng thời điểm t_e → Tường sắc nét!", 10.2, AQUA, "middle", bold=True)

    # Self-filtering callout
    fig.box(rx + rw / 2, 222, 330, 56, "Lọc tự thân (Self-Filter) + Vùng mù thân xe:|Xóa các tia đập vào ăng-ten / khung robot trước khi đưa vào SLAM!", fill=BLUE_L, c=BLUE, size=10)

    save("m02-01-lidar-deskew-motion.svg", fig)


def fig_02_fastlio_vs_liosam() -> None:
    """2.3, 2.4, 2.5, 2.7: So sánh trực quan FAST-LIO2 (IEKF) vs LIO-SAM (Factor Graph)."""
    fig = Fig(860, 335, "So sánh kiến trúc FAST-LIO2 (IEKF dạng thông tin) và LIO-SAM (Factor Graph iSAM2)")
    fig.text(430, 24, "Hai trường phái LIO hiện đại: Lọc IEKF siêu nhanh (FAST-LIO2) vs. Đồ thị nhân tử (LIO-SAM)", 14.2, INK, "middle", bold=True)

    # Left: FAST-LIO2
    fig.rect(25, 52, 395, 260, fill="#f3f8ff", c=BLUE, sw=1.5, r=8)
    fig.text(222, 74, "FAST-LIO2 (Lọc IEKF trên đa tạp)", 12, BLUE, "middle", bold=True)
    fig.box(222, 118, 345, 44, "IMU 200 Hz → Dự đoán x̂, P̂ & Deskew ngược|Không cần trích đặc trưng cạnh/mặt (Direct)", fill="#fff", c=BLUE, size=10)
    fig.arrow(222, 142, 222, 162, BLUE, 1.8)
    fig.box(222, 188, 345, 48, "Cập nhật IEKF dạng thông tin: K = (HᵀR⁻¹H + P̂⁻¹)⁻¹HᵀR⁻¹|Nghịch đảo 23×23 thay vì 1000×1000 → 10–100 Hz!", fill=BLUE_L, c=BLUE, size=10)
    fig.arrow(222, 214, 222, 234, BLUE, 1.8)
    fig.box(222, 260, 345, 44, "Bản đồ ikd-Tree tăng trưởng + Ước lượng extrinsic online|⚠ Không tự sửa quá khứ (cần gắn back-end loop riêng)", fill="#fff", c=ORANGE, size=10)

    # Right: LIO-SAM
    rx, ry, rw, rh = 440, 52, 395, 260
    fig.rect(rx, ry, rw, rh, fill="#f3fcf8", c=AQUA, sw=1.5, r=8)
    fig.text(rx + rw / 2, ry + 22, "LIO-SAM (Làm mượt Factor Graph / iSAM2)", 12, AQUA, "middle", bold=True)
    fig.box(rx + rw / 2, 118, 345, 44, "IMU Preintegration giữa 2 Keyframe + LiDAR Feature|Tách 2 tầng: IMU tốc độ cao + Đồ thị tốc độ Keyframe", fill="#fff", c=AQUA, size=10)
    fig.arrow(rx + rw / 2, 142, rx + rw / 2, 162, AQUA, 1.8)
    fig.box(rx + rw / 2, 188, 345, 48, "GTSAM iSAM2: Hợp nhất tự nhiên 4 loại nhân tử|IMU + LiDAR Odom + GPS tuyệt đối + Loop Closure", fill=AQUA_L, c=AQUA, size=10)
    fig.arrow(rx + rw / 2, 214, rx + rw / 2, 234, AQUA, 1.8)
    fig.box(rx + rw / 2, 260, 345, 44, "Tự sửa toàn bộ quỹ đạo quá khứ khi đóng vòng!|⚠ Tốn tài nguyên hơn khi bản đồ dài nhiều km", fill="#fff", c=ORANGE, size=10)

    save("m02-02-fastlio-vs-liosam.svg", fig)


def fig_03_evo_ate_rpe() -> None:
    """2.6: Đánh giá định lượng Mạch T3: ATE (tuyệt đối) vs RPE (tương đối)."""
    fig = Fig(860, 315, "Đánh giá định lượng SLAM (Mạch T3): Sai số ATE và RPE với công cụ evo")
    fig.text(430, 24, "Đo bằng con số (evo): Phân biệt ATE (nhất quán toàn cục) và RPE (độ trôi cục bộ theo đoạn)", 14, INK, "middle", bold=True)

    # Left: ATE vs RPE trajectory visual
    ax = fig.axes(
        60, 62, 430, 195,
        xlim=(0, 20), ylim=(-1, 11),
        title="Quỹ đạo Ground Truth vs. Quỹ đạo Ước lượng (sau căn chỉnh SE(3))",
        xlabel="X (m)",
        ylabel="Y (m)",
        xticks=(0, 5, 10, 15, 20),
        yticks=(0, 5, 10),
    )
    gt_x = [1, 6, 12, 17, 17, 11, 5, 1]
    gt_y = [1, 1, 1.5, 4, 8.5, 9.5, 9, 1.5]
    est_x = [1, 6.1, 12.3, 17.5, 17.8, 11.7, 5.8, 2.2]
    est_y = [1, 1.1, 1.8, 4.4, 9.2, 10.1, 9.5, 2.1]
    ax.line(gt_x, gt_y, INK, 2.4)
    ax.line(est_x, est_y, BLUE, 2.4, dash="5 3")

    # Draw ATE error segments in red
    for gx, gy, ex, ey in zip(gt_x[2:], gt_y[2:], est_x[2:], est_y[2:]):
        fig.path([ax.p(gx, gy), ax.p(ex, ey)], RED, 1.6)

    fig.legend(ax.x + 12, ax.y + 22, [
        (INK, "Ground Truth (MoCap / RTK / gz)"),
        (BLUE, "Quỹ đạo SLAM ước lượng"),
        (RED, "Sai số ATE tại từng mốc thời gian"),
    ], gap=15)

    # Right: Summary box on T3 statistical rules
    cx, cy, cw, ch = 520, 62, 315, 195
    fig.rect(cx, cy, cw, ch, fill="#fafafa", c=AXIS, sw=1, r=6)
    fig.text(cx + cw / 2, cy + 24, "Quy tắc Mạch T3 (Cấm 'Golden Run')", 11.8, RED, "middle", bold=True)
    notes = [
        "• ATE (evo_ape): Đo độ lệch toàn cục",
        "  (rất nhạy với lỗi quay góc ban đầu).",
        "• RPE (evo_rpe): Đo trôi cục bộ (%/m",
        "  hoặc độ/100m), đánh giá odometry.",
        "• Bắt buộc lặp N ≥ 5–10 lượt chạy:",
        "  báo cáo Mean, Std/P95 & Worst-case.",
        "• Ghi rõ: tên dataset, phương pháp",
        "  căn chỉnh (SE3) và commit hash!",
    ]
    for i, ln in enumerate(notes):
        fig.text(cx + 14, cy + 48 + i * 18, ln, 10.5, INK)

    save("m02-03-evo-ate-rpe.svg", fig)


def main() -> None:
    fig_01_lidar_deskew_motion()
    fig_02_fastlio_vs_liosam()
    fig_03_evo_ate_rpe()


if __name__ == "__main__":
    main()

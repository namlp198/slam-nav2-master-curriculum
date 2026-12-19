"""Sinh 5 hình minh họa SVG trực quan cho học phần M01 (Toán học SLAM & Ước lượng).

Chạy từ thư mục gốc repo:
    python slam-nav2-master-curriculum/01-estimation-slam-math/assets/make_figures.py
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


def fig_01_bayes_eskf_manifold() -> None:
    """1.1, 1.2, 1.3: Đa tạp SO(3), không gian tiếp tuyến (Exp/Log) và vòng lặp ESKF."""
    fig = Fig(860, 325, "Ước lượng trên đa tạp SO(3): Phép Exp/Log, Boxplus và Vòng lặp ESKF")
    fig.text(430, 24, "Đa tạp SO(3) & ESKF: Tại sao phải tối ưu trên không gian tiếp tuyến 3D thay vì cộng trực tiếp?", 14, INK, "middle", bold=True)

    # Left: Manifold sphere + tangent plane
    fig.rect(25, 52, 385, 250, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(217, 72, "A. Đa tạp cong G (SO(3)) & Không gian tiếp tuyến g (ℝ³)", 11.5, BLUE, "middle", bold=True)

    cx, cy, r = 195, 200, 72
    fig.circle(cx, cy, r, fill=BLUE_L, c=BLUE, w=1.8)
    # Equator ellipse
    pts_eq = [(cx + r * math.cos(t), cy + 20 * math.sin(t)) for t in linspace(0, 2 * math.pi, 60)]
    fig.path(pts_eq, BLUE, 1.0, dash="4 3")

    # Tangent plane at top (cx, cy - r)
    tx, ty = cx, cy - r
    plane = [(tx - 90, ty + 18), (tx + 55, ty - 24), (tx + 125, ty + 2), (tx - 20, ty + 44)]
    fig.path(plane, AQUA, 1.6, fill=AQUA_L, close=True, opacity=0.8)
    fig.circle(tx, ty, 5, fill=BLUE, c="#fff", w=1.5)
    fig.text(tx - 10, ty - 10, "R̂ (danh định)", 10.5, BLUE, "end", bold=True)

    # Tangent vector delta
    dx, dy = tx + 68, ty - 8
    fig.arrow(tx, ty, dx, dy, ORANGE, 2.2)
    fig.text(dx + 6, dy - 6, "δθ ∈ ℝ³ (sai số nhỏ)", 10, ORANGE, bold=True)

    # Retraction Exp down to manifold
    mx, my = cx + 52, cy - 50
    fig.arrow(dx, dy + 4, mx, my - 4, RED, 1.8, dash="4 3")
    fig.circle(mx, my, 5, fill=RED, c="#fff", w=1.5)
    fig.text(mx + 10, my + 8, "R' = R̂ ⊞ δθ\n= R̂·Exp(δθ)", 10, RED, bold=True)

    fig.text(217, 288, "Cộng góc 179° và −179° → 0° (SAI)  |  Dùng ⊞/⊟ → ±180° (ĐÚNG)", 10.2, INK, "middle", bold=True)

    # Right: ESKF loop diagram
    rx, ry, rw, rh = 440, 52, 395, 250
    fig.rect(rx, ry, rw, rh, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(rx + rw / 2, ry + 20, "B. Vòng lặp ESKF (Error-State Kalman Filter)", 11.5, AQUA, "middle", bold=True)

    fig.box(rx + 197, ry + 64, 330, 44, "1. Dự đoán IMU (200 Hz): Tích phân trạng thái danh định x̄|Lan truyền hiệp phương sai sai số P ← F P Fᵀ + Q", fill=BLUE_L, c=BLUE, size=10.2)
    fig.arrow(rx + 197, ry + 88, rx + 197, ry + 112, INK, 1.8)
    fig.box(rx + 197, ry + 138, 330, 44, "2. Cập nhật đo lường (LiDAR/GNSS): ν = z − h(x̄)|Tính hiệu chỉnh nhỏ δx̂ = K·ν (P 3×3 không suy biến!)", fill=AQUA_L, c=AQUA, size=10.2)
    fig.arrow(rx + 197, ry + 162, rx + 197, ry + 186, INK, 1.8)
    fig.box(rx + 197, ry + 212, 330, 44, "3. Bơm sai số & Reset: x̄ ← x̄ ⊞ δx̂  rồi  δx ← 0|Cập nhật dạng Joseph P ← (I−KH)P(I−KH)ᵀ + KRKᵀ", fill=ORANGE_L, c=ORANGE, size=10.2)

    save("m01-01-bayes-eskf-manifold.svg", fig)


def fig_02_factor_graph_sparsity() -> None:
    """1.4 & 1.6: Factor Graph SLAM <-> Cấu trúc thưa Hessian H & Huber Loss."""
    fig = Fig(860, 320, "Đồ thị nhân tử SLAM, cấu trúc ma trận Hessian thưa và hàm mất mát bền vững")
    fig.text(430, 24, "Full SLAM: Đồ thị nhân tử ↔ Ma trận Hessian thưa (Cholesky thưa) & M-Estimator chống đóng vòng giả", 13.8, INK, "middle", bold=True)

    # Left: Pose graph with loop closure
    fig.rect(25, 52, 395, 245, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(222, 72, "A. Pose Graph với 5 khung khóa (x₀..x₄) và 1 đóng vòng", 11.5, BLUE, "middle", bold=True)

    nodes = [(85, 130, "x₀"), (180, 110, "x₁"), (295, 120, "x₂"), (330, 210, "x₃"), (170, 235, "x₄")]
    # Odometry edges
    for i in range(4):
        x1, y1, _ = nodes[i]
        x2, y2, _ = nodes[i + 1]
        fig.path([(x1, y1), (x2, y2)], BLUE, 2.2)
    # Loop closure edge x4 -> x0
    fig.path([nodes[4][:2], nodes[0][:2]], RED, 2.4, dash="5 4")
    fig.text(105, 195, "Loop Closure\n(Huber/Cauchy)", 9.8, RED, "middle", bold=True)
    # Prior anchor on x0
    fig.rect(52, 82, 66, 22, fill=AQUA_L, c=AQUA, sw=1.2, r=4)
    fig.text(85, 97, "Prior (Neo)", 9.5, AQUA, "middle", bold=True)
    fig.path([(85, 104), (85, 114)], AQUA, 1.6)

    for x, y, lbl in nodes:
        fig.circle(x, y, 16, fill="#fff", c=BLUE, w=2.0)
        fig.text(x, y + 4, lbl, 11, INK, "middle", bold=True)

    fig.text(222, 282, "Không có Prior → Hessian thiếu hạng (Gauge Freedom)!", 10.2, MUTED, "middle", bold=True)

    # Right: Sparse Hessian 5x5 block matrix
    rx, ry, rw, rh = 450, 52, 385, 245
    fig.rect(rx, ry, rw, rh, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(rx + rw / 2, ry + 20, "B. Cấu trúc thưa của Hessian H = JᵀΣ⁻¹J", 11.5, ORANGE, "middle", bold=True)

    gx, gy, cell = rx + 42, ry + 45, 34
    edges_blk = {(0, 0), (1, 1), (2, 2), (3, 3), (4, 4),
                 (0, 1), (1, 0), (1, 2), (2, 1), (2, 3), (3, 2), (3, 4), (4, 3)}
    loop_blk = {(0, 4), (4, 0)}
    for r in range(5):
        fig.text(gx - 12, gy + r * cell + 21, f"x{r}", 10, MUTED, "end")
        fig.text(gx + r * cell + 17, gy - 6, f"x{r}", 10, MUTED, "middle")
        for c in range(5):
            if (r, c) in loop_blk:
                fill, col = "#fde8e8", RED
            elif (r, c) in edges_blk:
                fill, col = BLUE_L, BLUE
            else:
                fill, col = "#fff", "#e6e6e6"
            fig.rect(gx + c * cell, gy + r * cell, cell - 2, cell - 2, fill=fill, c=col, sw=1.0, r=3)

    # Legend on right of matrix
    lx = gx + 5 * cell + 18
    fig.rect(lx, gy + 12, 16, 16, fill=BLUE_L, c=BLUE, sw=1)
    fig.text(lx + 24, gy + 24, "Khối Odometry\n(đường chéo)", 10, INK)
    fig.rect(lx, gy + 62, 16, 16, fill="#fde8e8", c=RED, sw=1)
    fig.text(lx + 24, gy + 74, "Khối Loop Closure\n(ngoài đường chéo)", 10, RED)
    fig.rect(lx, gy + 112, 16, 16, fill="#fff", c="#ccc", sw=1)
    fig.text(lx + 24, gy + 124, "Khối = 0 (Thưa)\nGiải O(N) bằng\nCholesky thưa!", 10, AQUA, bold=True)

    save("m01-02-factor-graph-sparsity.svg", fig)


def fig_03_imu_allan_preintegration() -> None:
    """1.5: Allan Variance (nhiễu trắng vs bias random walk) & IMU Preintegration."""
    fig = Fig(860, 320, "Phân tích phương sai Allan và Tiền tích phân IMU giữa hai khung khóa")
    fig.text(430, 24, "Mô hình IMU: Đọc thông số nhiễu từ Biểu đồ Allan & Nén 200 mẫu thành 1 nhân tử Preintegration", 14, INK, "middle", bold=True)

    # Left: Conceptual Allan Deviation log-log plot
    ax = fig.axes(
        65, 65, 360, 195,
        xlim=(0.1, 1000), ylim=(0.0005, 0.05),
        title="A. Biểu đồ Độ lệch chuẩn Allan σ(τ) (log-log)",
        xlabel="Thời gian lấy trung bình τ (s)",
        ylabel="Allan Deviation σ(τ)",
        xticks=(0.1, 1, 10, 100, 1000),
        yticks=(0.001, 0.01, 0.05),
        logx=True,
    )
    # Approximate V-shape in linear-y (visual schematic)
    taus = [0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1000.0]
    sigmas = [0.038, 0.022, 0.012, 0.007, 0.0045, 0.0042, 0.0065, 0.012, 0.022]
    ax.line(taus, sigmas, BLUE, 2.5)
    fig.circle(ax.px(1.0), ax.py(0.012), 4.5, fill=AQUA, c="#fff")
    fig.text(ax.px(1.0) + 6, ax.py(0.012) - 8, "τ=1s: White Noise (N)", 9.8, AQUA, bold=True)
    fig.circle(ax.px(30.0), ax.py(0.0042), 4.5, fill=ORANGE, c="#fff")
    fig.text(ax.px(30.0), ax.py(0.0042) - 12, "Bias Instability", 9.8, ORANGE, "middle", bold=True)
    fig.text(ax.px(250.0), ax.py(0.026), "Độ dốc +1/2:\nBias Random Walk (K)", 9.8, RED, "middle", bold=True)

    # Right: IMU Preintegration schematic
    rx, ry, rw, rh = 455, 65, 380, 195
    fig.rect(rx, ry, rw, rh, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(rx + rw / 2, ry + 20, "B. Tiền tích phân (Preintegration) giữa 2 Keyframe", 11.5, AQUA, "middle", bold=True)

    fig.box(rx + 60, ry + 88, 76, 46, "Keyframe i|(T_i, v_i, b_i)", fill=BLUE_L, c=BLUE, size=10)
    fig.box(rx + 320, ry + 88, 76, 46, "Keyframe j|(T_j, v_j, b_j)", fill=BLUE_L, c=BLUE, size=10)

    # 10 tiny IMU ticks between i and j
    for k in range(10):
        tx = rx + 110 + k * 17
        fig.path([(tx, ry + 78), (tx, ry + 98)], ORANGE, 1.8)
    fig.text(rx + 190, ry + 64, "200 mẫu IMU (200 Hz)", 10, ORANGE, "middle", bold=True)

    # Compressed factor box below
    fig.arrow(rx + 190, ry + 102, rx + 190, ry + 126, AQUA, 2.0)
    fig.box(rx + 190, ry + 154, 280, 44, "1 Nhân tử duy nhất: (ΔR_ij, Δv_ij, Δp_ij)|Đổi bias b → sửa bậc nhất J_b·δb (KHÔNG tích phân lại!)", fill=AQUA_L, c=AQUA, size=9.8)

    save("m01-03-imu-allan-preintegration.svg", fig)


def fig_04_scan_matching_degeneracy() -> None:
    """1.7 & 1.8: ICP điểm-mặt phẳng & Suy biến hành lang (Hessian eigenvalues)."""
    fig = Fig(860, 315, "Scan Matching: ICP điểm-mặt phẳng và Suy biến hành lang dài")
    fig.text(430, 24, "Scan Matching thực chiến: Tại sao ICP điểm-mặt hội tụ nhanh hơn & Suy biến hành lang dài", 14, INK, "middle", bold=True)

    # Left: Point-to-Point vs Point-to-Plane
    fig.rect(25, 52, 395, 240, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(222, 72, "A. ICP Điểm–Điểm vs. ICP Điểm–Mặt phẳng", 11.5, BLUE, "middle", bold=True)

    # Target wall line
    fig.path([(65, 195), (380, 195)], INK, 2.5)
    fig.text(375, 212, "Tường đích (Bản đồ)", 10, INK, "end", bold=True)
    # Target points
    for x in (90, 165, 240, 315):
        fig.circle(x, 195, 4.5, fill=BLUE, c="#fff")
    # Source points shifted up and right
    src = [(130, 130), (205, 130), (280, 130)]
    for x, y in src:
        fig.circle(x, y, 4.5, fill=ORANGE, c="#fff")
    # Point-to-point diagonal pull (left point)
    fig.arrow(130, 135, 93, 190, RED, 1.8, dash="4 3")
    fig.text(85, 158, "Điểm–Điểm\n(kéo chéo,\ntrượt chậm)", 9.5, RED, "middle")
    # Point-to-plane perpendicular pull (right points)
    fig.arrow(205, 135, 205, 190, AQUA, 2.2)
    fig.arrow(280, 135, 280, 190, AQUA, 2.2)
    fig.text(280, 114, "Điểm–Mặt phẳng: nᵀ(Rp+t−q)\n(trượt tự do dọc tường, nhanh ×5)", 9.8, AQUA, "middle", bold=True)

    # Right: Corridor degeneracy
    rx, ry, rw, rh = 445, 52, 390, 240
    fig.rect(rx, ry, rw, rh, fill="#fafafa", c=AXIS, sw=1, r=8)
    fig.text(rx + rw / 2, ry + 20, "B. Suy biến hành lang dài (Corridor Degeneracy)", 11.5, RED, "middle", bold=True)

    # Two parallel walls
    fig.path([(rx + 35, ry + 75), (rx + 355, ry + 75)], INK, 3.0)
    fig.path([(rx + 35, ry + 185), (rx + 355, ry + 185)], INK, 3.0)
    # Robot in middle
    rcx, rcy = rx + 195, ry + 130
    fig.rect(rcx - 24, rcy - 16, 48, 32, fill=BLUE_L, c=BLUE, sw=1.6, r=5)
    # Strong constraint perpendicular to walls
    fig.arrow(rcx, rcy - 18, rcx, ry + 80, AQUA, 2.0)
    fig.arrow(rcx, rcy + 18, rcx, ry + 180, AQUA, 2.0)
    fig.text(rcx + 12, ry + 95, "λ_max lớn (bị kẹp chặt)", 9.8, AQUA, bold=True)
    # Weak constraint along corridor
    fig.arrow(rcx + 26, rcy, rcx + 120, rcy, RED, 2.2, dash="5 4")
    fig.arrow(rcx - 26, rcy, rcx - 120, rcy, RED, 2.2, dash="5 4")
    fig.text(rcx, rcy + 34, "λ_min ≈ 0 (Trượt tự do dọc hành lang!)", 10, RED, "middle", bold=True)
    fig.text(rx + rw / 2, ry + 220, "Giải pháp: Kiểm tra phổ trị riêng của JᵀJ → khóa hướng suy biến, tin IMU/Odom", 9.8, INK, "middle", bold=True)

    save("m01-04-scan-matching-degeneracy.svg", fig)


def fig_05_nees_nis_consistency() -> None:
    """1.9: Kiểm định tính nhất quán bộ ước lượng (NEES / NIS và băng tin cậy chi^2)."""
    fig = Fig(860, 315, "Kiểm định tính nhất quán của bộ ước lượng bằng NEES và NIS")
    fig.text(430, 24, "Đo lường trung thực (NEES/NIS): Phân biệt bộ lọc nhất quán với bộ lọc quá tự tin (Overconfident)", 14, INK, "middle", bold=True)

    ax = fig.axes(
        65, 62, 500, 195,
        xlim=(0, 50), ylim=(0, 14),
        title="Giá trị trung bình NEES (3 bậc tự do, kỳ vọng = 3.0) qua 50 bước",
        xlabel="Bước thời gian k",
        ylabel="NEES = eᵀ P⁻¹ e",
        xticks=(0, 10, 20, 30, 40, 50),
        yticks=(0, 3, 6, 9, 12),
    )
    # 95% acceptance band for 3 DoF (N=10 Monte Carlo runs ~ [1.8, 4.5])
    y_lo, y_hi = ax.py(1.8), ax.py(4.5)
    fig.rect(ax.x, y_hi, ax.w, y_lo - y_hi, fill="#e6f9f2", c="none")
    fig.path([(ax.x, y_hi), (ax.x + ax.w, y_hi)], AQUA, 1.4, dash="5 4")
    fig.path([(ax.x, y_lo), (ax.x + ax.w, y_lo)], AQUA, 1.4, dash="5 4")
    fig.text(ax.x + 8, y_hi - 6, "Băng tin cậy χ² 95% (nhất quán)", 10, AQUA, bold=True)

    ks = list(range(0, 51, 2))
    nees_ok = [2.9 + 0.6 * math.sin(k * 0.4) + 0.3 * math.cos(k * 0.9) for k in ks]
    nees_bad = [2.8 + 0.18 * k + 0.5 * math.sin(k * 0.5) for k in ks]
    ax.line(ks, nees_ok, AQUA, 2.5)
    ax.line(ks, nees_bad, RED, 2.5)

    fig.legend(ax.x + 12, ax.y + 22, [
        (RED, "Bộ lọc lạc quan quá mức (P nhỏ giả → NEES tăng vọt!)"),
        (AQUA, "Bộ lọc nhất quán (NEES dao động quanh 3.0)"),
    ], gap=16)

    # Right explanation card
    cx, cy, cw, ch = 595, 62, 240, 195
    fig.rect(cx, cy, cw, ch, fill="#fafafa", c=AXIS, sw=1, r=6)
    fig.text(cx + cw / 2, cy + 24, "Ý nghĩa thực chiến", 12, BLUE, "middle", bold=True)
    lines = [
        "• NEES cần Ground Truth:",
        "  kiểm tra độ trung thực của P.",
        "• NIS không cần Ground Truth:",
        "  chạy online ngay trên robot!",
        "• NEES/NIS ≫ m:",
        "  Q hoặc R đặt quá nhỏ.",
        "• NEES/NIS ≪ m:",
        "  P quá bảo thủ (lãng phí đo).",
    ]
    for i, ln in enumerate(lines):
        fig.text(cx + 12, cy + 50 + i * 18, ln, 10.5, INK)

    save("m01-05-nees-nis-consistency.svg", fig)


def main() -> None:
    fig_01_bayes_eskf_manifold()
    fig_02_factor_graph_sparsity()
    fig_03_imu_allan_preintegration()
    fig_04_scan_matching_degeneracy()
    fig_05_nees_nis_consistency()


if __name__ == "__main__":
    main()

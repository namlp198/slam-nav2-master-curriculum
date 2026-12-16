"""LAB-01-07 — lời giải tham khảo: IMU preintegration (Forster) + kiểm chứng. Chỉ xem sau khi tự làm.

Trạng thái: (R, v, p) với R là ma trận 3×3 (list), v và p là list 3. Trọng lực g là vector trong frame thế giới.
"""
import math

import mini_linalg as la

N3 = 3


def _vadd(a, b):
    return [x + y for x, y in zip(a, b)]


def _vsc(a, k):
    return [k * x for x in a]


def _mm(a, b):
    return la.matmul(a, b)


class Preint:
    """Kết quả preintegration giữa hai keyframe, tính tại bias tham chiếu (bg, ba)."""

    def __init__(self, bg, ba, sig_g=0.0, sig_a=0.0):
        self.bg, self.ba = list(bg), list(ba)
        self.dR, self.dv, self.dp, self.T = la.eye(3), [0.0] * 3, [0.0] * 3, 0.0
        self.J_R_bg = la.zeros(3)
        self.J_v_bg, self.J_v_ba = la.zeros(3), la.zeros(3)
        self.J_p_bg, self.J_p_ba = la.zeros(3), la.zeros(3)
        self.sig_g, self.sig_a = sig_g, sig_a
        self.cov = la.zeros(9)          # Σ của (δφ, δv, δp)


def preintegrate(imu, dt, bg, ba, sig_g=0.0, sig_a=0.0):
    pre = Preint(bg, ba, sig_g, sig_a)
    Qn = la.zeros(6)
    for i in range(3):
        Qn[i][i] = sig_g ** 2
        Qn[3 + i][3 + i] = sig_a ** 2
    for w_m, a_m in imu:
        a = [a_m[i] - ba[i] for i in range(3)]
        w = [(w_m[i] - bg[i]) * dt for i in range(3)]
        dR, dv = pre.dR, pre.dv
        ax = la.hat(a)
        dRa = la.matvec(dR, a)
        dR_ax = _mm(dR, ax)
        Expw = la.so3_exp(w)
        Jr = la.so3_right_jacobian(w)
        # ---- đạo hàm theo bias: dùng giá trị TRƯỚC khi cập nhật ----
        pre.J_p_ba = la.sub(la.add(pre.J_p_ba, la.scale(pre.J_v_ba, dt)), la.scale(dR, 0.5 * dt * dt))
        pre.J_p_bg = la.add(la.add(pre.J_p_bg, la.scale(pre.J_v_bg, dt)),
                            la.scale(_mm(dR_ax, pre.J_R_bg), -0.5 * dt * dt))
        pre.J_v_ba = la.sub(pre.J_v_ba, la.scale(dR, dt))
        pre.J_v_bg = la.sub(pre.J_v_bg, la.scale(_mm(dR_ax, pre.J_R_bg), dt))
        # ---- hiệp phương sai (lan truyền sai số, bài 1.5 mục 4.5) ----
        ExpT = la.transpose(Expw)                                               # Exp(−w) = Exp(w)ᵀ
        if sig_g > 0 or sig_a > 0:                                              # bỏ qua khi không cần covariance
            A = la.eye(9)
            for r in range(3):
                for c in range(3):
                    A[r][c] = ExpT[r][c]
            Mv = la.scale(dR_ax, -dt)
            Mp = la.scale(dR_ax, -0.5 * dt * dt)
            for r in range(3):
                for c in range(3):
                    A[3 + r][c] = Mv[r][c]
                    A[6 + r][c] = Mp[r][c]
                A[6 + r][3 + r] = dt
            B = la.zeros(9, 6)
            BJ = la.scale(Jr, dt)
            BV = la.scale(dR, dt)
            BP = la.scale(dR, 0.5 * dt * dt)
            for r in range(3):
                for c in range(3):
                    B[r][c] = BJ[r][c]
                    B[3 + r][3 + c] = BV[r][c]
                    B[6 + r][3 + c] = BP[r][c]
            pre.cov = la.add(la.matmul(la.matmul(A, pre.cov), la.transpose(A)),
                             la.matmul(la.matmul(B, Qn), la.transpose(B)))
        # ---- cập nhật ΔR, Δv, Δp (Δp dùng Δv và ΔR cũ) ----
        pre.dp = _vadd(pre.dp, _vadd(_vsc(dv, dt), _vsc(dRa, 0.5 * dt * dt)))
        pre.dv = _vadd(dv, _vsc(dRa, dt))
        pre.J_R_bg = la.sub(_mm(ExpT, pre.J_R_bg), la.scale(Jr, dt))
        pre.dR = _mm(dR, Expw)
        pre.T += dt
    return pre


def predict(state_i, pre, g, dR=None, dv=None, dp=None):
    Ri, vi, pi = state_i
    dR = pre.dR if dR is None else dR
    dv = pre.dv if dv is None else dv
    dp = pre.dp if dp is None else dp
    T = pre.T
    Rj = _mm(Ri, dR)
    vj = _vadd(_vadd(vi, _vsc(g, T)), la.matvec(Ri, dv))
    pj = _vadd(_vadd(_vadd(pi, _vsc(vi, T)), _vsc(g, 0.5 * T * T)), la.matvec(Ri, dp))
    return Rj, vj, pj


def integrate_direct(state_i, imu, dt, bg, ba, g):
    """Tích phân từng mẫu IMU từ trạng thái đầu (đối chứng cho preintegration)."""
    R, v, p = state_i
    R = [r[:] for r in R]
    v, p = list(v), list(p)
    for w_m, a_m in imu:
        a = [a_m[i] - ba[i] for i in range(3)]
        w = [(w_m[i] - bg[i]) * dt for i in range(3)]
        aw = _vadd(la.matvec(R, a), g)
        p = _vadd(p, _vadd(_vsc(v, dt), _vsc(aw, 0.5 * dt * dt)))
        v = _vadd(v, _vsc(aw, dt))
        R = _mm(R, la.so3_exp(w))
    return R, v, p


def correct_bias(pre, bg_new, ba_new):
    """Hiệu chỉnh bậc nhất ΔR, Δv, Δp khi bias đổi từ bias tham chiếu sang (bg_new, ba_new), không tích phân lại."""
    dbg = [bg_new[i] - pre.bg[i] for i in range(3)]
    dba = [ba_new[i] - pre.ba[i] for i in range(3)]
    dR = _mm(pre.dR, la.so3_exp(la.matvec(pre.J_R_bg, dbg)))
    dv = _vadd(_vadd(pre.dv, la.matvec(pre.J_v_bg, dbg)), la.matvec(pre.J_v_ba, dba))
    dp = _vadd(_vadd(pre.dp, la.matvec(pre.J_p_bg, dbg)), la.matvec(pre.J_p_ba, dba))
    return dR, dv, dp


def residual(state_i, state_j, pre, g):
    """r = [r_ΔR(3), r_Δv(3), r_Δp(3)] của factor IMU (bài 1.5 mục 4.5)."""
    Ri, vi, pi = state_i
    Rj, vj, pj = state_j
    RiT = la.transpose(Ri)
    T = pre.T
    r_R = la.so3_log(_mm(_mm(la.transpose(pre.dR), RiT), Rj))
    r_v = [a - b for a, b in zip(la.matvec(RiT, _vadd(_vadd(vj, [-x for x in vi]), _vsc(g, -T))), pre.dv)]
    d = _vadd(_vadd(_vadd(pj, [-x for x in pi]), _vsc(vi, -T)), _vsc(g, -0.5 * T * T))
    r_p = [a - b for a, b in zip(la.matvec(RiT, d), pre.dp)]
    return r_R + r_v + r_p

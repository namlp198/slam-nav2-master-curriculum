"""Bộ dữ liệu pose graph SE(2) cho LAB-01-05/01-06 (hạ tầng cho sẵn, không sửa).

Robot đi hình vuông cạnh n_side*step mét, `laps` vòng (mặc định 1.25), mỗi bước đi thẳng `step` mét; tại góc
quay thêm 90°. Odometry có nhiễu và bias góc; ta cũng sinh loop closure ĐÚNG và (tùy chọn) một loop closure SAI.

Cạnh là dict: {"i","j","z":(dx,dy,dth),"sig":(σ_t, σ_t, σ_θ),"kind":"odom"|"loop"|"wrong"}.
"""
import math
import random


def se2_mul(a, b):
    c, s = math.cos(a[2]), math.sin(a[2])
    return (a[0] + c * b[0] - s * b[1], a[1] + s * b[0] + c * b[1], wrap(a[2] + b[2]))


def se2_inv(a):
    c, s = math.cos(a[2]), math.sin(a[2])
    return (-(c * a[0] + s * a[1]), -(-s * a[0] + c * a[1]), -a[2])


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def make_dataset(seed=0, n_side=7, step=1.0, laps=1.25, sig_t=0.03, sig_th=0.01, bias_th=0.004,
                 wrong_lc=True, loop_sig=(0.05, 0.05, 0.01)):
    rng = random.Random(seed)
    n = int(round(4 * n_side * laps))
    truth = [(0.0, 0.0, 0.0)]
    rel_true = []
    for k in range(n):
        turn = math.pi / 2 if (k + 1) % n_side == 0 else 0.0
        rel = (step, 0.0, turn)
        rel_true.append(rel)
        truth.append(se2_mul(truth[-1], rel))
    edges, odom = [], [(0.0, 0.0, 0.0)]
    for k, rel in enumerate(rel_true):
        z = (rel[0] + rng.gauss(0, sig_t), rng.gauss(0, sig_t), rel[2] + bias_th + rng.gauss(0, sig_th))
        edges.append(dict(i=k, j=k + 1, z=z, sig=(sig_t, sig_t, sig_th), kind="odom"))
        odom.append(se2_mul(odom[-1], z))
    # loop closure đúng: trùng vị trí sau mỗi vòng (nút 4*n_side ≡ nút 0, nút 4*n_side+n_side ≡ nút n_side)
    for i, j in ((0, 4 * n_side), (n_side, 5 * n_side)):
        if j <= n:
            zt = se2_mul(se2_inv(truth[i]), truth[j])
            z = (zt[0] + rng.gauss(0, loop_sig[0]), zt[1] + rng.gauss(0, loop_sig[1]), zt[2] + rng.gauss(0, loop_sig[2]))
            edges.append(dict(i=i, j=j, z=z, sig=loop_sig, kind="loop"))
    if wrong_lc:   # nhận nhầm hai nơi giống nhau (perceptual aliasing): hai nút xa nhau bị khẳng định "cùng chỗ"
        edges.append(dict(i=n_side + 3, j=3 * n_side + 3, z=(0.1, 0.0, 0.0), sig=(0.05, 0.05, 0.01), kind="wrong"))
    return dict(truth=truth, odom=odom, edges=edges, n=n, n_side=n_side)

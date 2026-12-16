"""Hình học 3D bổ sung cho lab M02 (hạ tầng cho sẵn). Dùng cùng 01-estimation-slam-math/implementations/common/mini_linalg.py.

- quat_to_R / R_to_quat: quaternion thứ tự (x, y, z, w) như ROS/TUM.
- horn_rotation(A, B): R cực tiểu Σ‖R a_i − b_i‖² (phương pháp Horn, không cần SVD).
"""
import math

import mini_linalg as ml


def quat_to_R(q):
    x, y, z, w = q
    n = math.sqrt(x * x + y * y + z * z + w * w)
    x, y, z, w = x / n, y / n, z / n, w / n
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]


def R_to_quat(r):
    """Trả (x, y, z, w) với w ≥ 0."""
    t = r[0][0] + r[1][1] + r[2][2]
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        w, x, y, z = 0.25 * s, (r[2][1] - r[1][2]) / s, (r[0][2] - r[2][0]) / s, (r[1][0] - r[0][1]) / s
    elif r[0][0] > r[1][1] and r[0][0] > r[2][2]:
        s = math.sqrt(1.0 + r[0][0] - r[1][1] - r[2][2]) * 2
        w, x, y, z = (r[2][1] - r[1][2]) / s, 0.25 * s, (r[0][1] + r[1][0]) / s, (r[0][2] + r[2][0]) / s
    elif r[1][1] > r[2][2]:
        s = math.sqrt(1.0 + r[1][1] - r[0][0] - r[2][2]) * 2
        w, x, y, z = (r[0][2] - r[2][0]) / s, (r[0][1] + r[1][0]) / s, 0.25 * s, (r[1][2] + r[2][1]) / s
    else:
        s = math.sqrt(1.0 + r[2][2] - r[0][0] - r[1][1]) * 2
        w, x, y, z = (r[1][0] - r[0][1]) / s, (r[0][2] + r[2][0]) / s, (r[1][2] + r[2][1]) / s, 0.25 * s
    if w < 0:
        x, y, z, w = -x, -y, -z, -w
    return (x, y, z, w)


def horn_rotation(A, B):
    """R ∈ SO(3) sao cho B_i ≈ R A_i (cực tiểu Σ‖R a_i − b_i‖²). A, B: danh sách vector 3 (đã trừ trọng tâm nếu cần).
    Nếu dữ liệu suy biến (hạng < 2), nghiệm không duy nhất: hàm vẫn trả một nghiệm tối ưu."""
    S = [[0.0] * 3 for _ in range(3)]
    for a, b in zip(A, B):
        for i in range(3):
            for j in range(3):
                S[i][j] += a[i] * b[j]
    Sxx, Sxy, Sxz = S[0]
    Syx, Syy, Syz = S[1]
    Szx, Szy, Szz = S[2]
    N = [[Sxx + Syy + Szz, Syz - Szy, Szx - Sxz, Sxy - Syx],
         [Syz - Szy, Sxx - Syy - Szz, Sxy + Syx, Szx + Sxz],
         [Szx - Sxz, Sxy + Syx, -Sxx + Syy - Szz, Syz + Szy],
         [Sxy - Syx, Szx + Sxz, Syz + Szy, -Sxx - Syy + Szz]]
    vals, vecs = ml.eig_sym(N)
    w, x, y, z = (vecs[0][0], vecs[1][0], vecs[2][0], vecs[3][0])
    return quat_to_R((x, y, z, w))


def rot_angle(R):
    """Góc quay (rad) của R."""
    return math.sqrt(sum(c * c for c in ml.so3_log(R)))


def vadd(a, b):
    return [x + y for x, y in zip(a, b)]


def vsub(a, b):
    return [x - y for x, y in zip(a, b)]

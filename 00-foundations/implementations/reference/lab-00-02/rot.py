"""LAB-00-02: chuyển đổi Euler (RPY) <-> quaternion <-> ma trận quay. Chỉ dùng thư viện chuẩn.
Quy ước REP-103: R = Rz(yaw) @ Ry(pitch) @ Rx(roll); quaternion (x, y, z, w)."""
import math

def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]

def transpose(A):
    return [[A[j][i] for j in range(3)] for i in range(3)]

def rx(a): c, s = math.cos(a), math.sin(a); return [[1, 0, 0], [0, c, -s], [0, s, c]]
def ry(a): c, s = math.cos(a), math.sin(a); return [[c, 0, s], [0, 1, 0], [-s, 0, c]]
def rz(a): c, s = math.cos(a), math.sin(a); return [[c, -s, 0], [s, c, 0], [0, 0, 1]]

def rpy_to_matrix(roll, pitch, yaw):
    return matmul(rz(yaw), matmul(ry(pitch), rx(roll)))

def matrix_to_rpy(R, eps=1e-9):
    """Trả (roll, pitch, yaw). Gần gimbal lock (|pitch| ~ pi/2): đặt roll = 0 và dồn phần còn lại vào yaw."""
    s = -R[2][0]
    s = max(-1.0, min(1.0, s))
    pitch = math.asin(s)
    if abs(s) < 1.0 - eps:
        roll = math.atan2(R[2][1], R[2][2])
        yaw = math.atan2(R[1][0], R[0][0])
    else:
        roll = 0.0
        yaw = math.atan2(-R[0][1], R[1][1])
    return roll, pitch, yaw

def quat_normalize(q):
    n = math.sqrt(sum(c * c for c in q))
    return tuple(c / n for c in q)

def quat_mul(a, b):
    """a ⊗ b, quaternion (x, y, z, w). Quay b trước, a sau."""
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw,
            aw * bw - ax * bx - ay * by - az * bz)

def quat_conj(q): return (-q[0], -q[1], -q[2], q[3])

def axis_angle_to_quat(axis, angle):
    n = math.sqrt(sum(c * c for c in axis))
    s = math.sin(angle / 2) / n
    return (axis[0] * s, axis[1] * s, axis[2] * s, math.cos(angle / 2))

def quat_to_axis_angle(q):
    q = quat_normalize(q)
    if q[3] < 0: q = tuple(-c for c in q)          # chọn nửa cầu w >= 0
    s = math.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2)
    if s < 1e-12: return (1.0, 0.0, 0.0), 0.0
    return (q[0] / s, q[1] / s, q[2] / s), 2 * math.atan2(s, q[3])

def rpy_to_quat(roll, pitch, yaw):
    qx = axis_angle_to_quat((1, 0, 0), roll)
    qy = axis_angle_to_quat((0, 1, 0), pitch)
    qz = axis_angle_to_quat((0, 0, 1), yaw)
    return quat_normalize(quat_mul(qz, quat_mul(qy, qx)))

def quat_to_matrix(q):
    x, y, z, w = quat_normalize(q)
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]

def matrix_to_quat(R):
    """Phương pháp Shepperd: chọn nhánh theo phần tử lớn nhất để ổn định số."""
    t = R[0][0] + R[1][1] + R[2][2]
    if t > 0:
        s = math.sqrt(t + 1) * 2
        q = ((R[2][1] - R[1][2]) / s, (R[0][2] - R[2][0]) / s, (R[1][0] - R[0][1]) / s, s / 4)
    elif R[0][0] > R[1][1] and R[0][0] > R[2][2]:
        s = math.sqrt(1 + R[0][0] - R[1][1] - R[2][2]) * 2
        q = (s / 4, (R[0][1] + R[1][0]) / s, (R[0][2] + R[2][0]) / s, (R[2][1] - R[1][2]) / s)
    elif R[1][1] > R[2][2]:
        s = math.sqrt(1 + R[1][1] - R[0][0] - R[2][2]) * 2
        q = ((R[0][1] + R[1][0]) / s, s / 4, (R[1][2] + R[2][1]) / s, (R[0][2] - R[2][0]) / s)
    else:
        s = math.sqrt(1 + R[2][2] - R[0][0] - R[1][1]) * 2
        q = ((R[0][2] + R[2][0]) / s, (R[1][2] + R[2][1]) / s, s / 4, (R[1][0] - R[0][1]) / s)
    return quat_normalize(q)

def quat_to_rpy(q): return matrix_to_rpy(quat_to_matrix(q))

def rot_distance(R1, R2):
    """Góc (rad) của phép quay tương đối R1ᵀR2. Dùng atan2 (không dùng acos: mất chính xác khi góc nhỏ)."""
    Rr = matmul(transpose(R1), R2)
    vx, vy, vz = (Rr[2][1] - Rr[1][2]) / 2, (Rr[0][2] - Rr[2][0]) / 2, (Rr[1][0] - Rr[0][1]) / 2
    return math.atan2(math.sqrt(vx * vx + vy * vy + vz * vz), (Rr[0][0] + Rr[1][1] + Rr[2][2] - 1) / 2)

def quat_slerp(a, b, t):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0: b = tuple(-c for c in b); d = -d     # đi đường ngắn
    if d > 0.9995:                                  # gần nhau: nội suy tuyến tính
        return quat_normalize(tuple(x + t * (y - x) for x, y in zip(a, b)))
    th = math.acos(d)
    s1, s2 = math.sin((1 - t) * th) / math.sin(th), math.sin(t * th) / math.sin(th)
    return quat_normalize(tuple(s1 * x + s2 * y for x, y in zip(a, b)))

"""LAB-04-02 — tham khảo: EKF phẳng [x, y, yaw, v, w] hợp nhất odometry, gyro và vị trí tuyệt đối, có loại ngoại lai Mahalanobis."""
import math

import mini_linalg as ml

# ngưỡng chi-bình phương (bậc tự do → mức tin cậy 95 % và 99 %)
CHI2 = {1: (3.841, 6.635), 2: (5.991, 9.210), 3: (7.815, 11.345)}


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def mahalanobis2(innov, S):
    """d² = νᵀ S⁻¹ ν."""
    y = ml.solve(S, innov)
    return sum(a * b for a, b in zip(innov, y))


class EKF2D:
    IDX = {"x": 0, "y": 1, "yaw": 2, "v": 3, "w": 4}

    def __init__(self, x0, P0, q=(1e-4, 1e-4, 1e-4, 0.5, 0.5)):
        """x0 = [x, y, yaw, v, w]; P0: ma trận 5×5; q: mật độ nhiễu quá trình (đơn vị²/s) trên từng trạng thái."""
        self.x = list(x0)
        self.P = [row[:] for row in P0]
        self.q = list(q)
        self.t = None
        self.rejected = 0
        self.accepted = 0

    def predict(self, dt):
        x, y, th, v, w = self.x
        thm = th + 0.5 * w * dt
        self.x = [x + v * math.cos(thm) * dt, y + v * math.sin(thm) * dt, wrap(th + w * dt), v, w]
        F = ml.eye(5)
        F[0][2] = -v * math.sin(thm) * dt
        F[0][3] = math.cos(thm) * dt
        F[0][4] = -0.5 * v * math.sin(thm) * dt * dt
        F[1][2] = v * math.cos(thm) * dt
        F[1][3] = math.sin(thm) * dt
        F[1][4] = 0.5 * v * math.cos(thm) * dt * dt
        F[2][4] = dt
        Q = [[0.0] * 5 for _ in range(5)]
        for i in range(5):
            Q[i][i] = self.q[i] * dt
        self.P = ml.sym(ml.add(ml.matmul(ml.matmul(F, self.P), ml.transpose(F)), Q))

    def update(self, names, z, R, gate=None):
        """Cập nhật tuyến tính theo các trạng thái `names` (ví dụ ['v', 'w'] hoặc ['x', 'y']).
        gate: None hoặc ngưỡng d² (loại phép đo nếu d² > gate). Trả (chấp_nhận, d²). Trạng thái yaw dùng hiệu có bọc góc."""
        idx = [self.IDX[n] for n in names]
        H = [[1.0 if j == i else 0.0 for j in range(5)] for i in idx]
        innov = [z[k] - self.x[i] for k, i in enumerate(idx)]
        for k, i in enumerate(idx):
            if i == 2:
                innov[k] = wrap(innov[k])
        S = ml.add(ml.matmul(ml.matmul(H, self.P), ml.transpose(H)), R)
        d2 = mahalanobis2(innov, S)
        if gate is not None and d2 > gate:
            self.rejected += 1
            return False, d2
        K = ml.matmul(ml.matmul(self.P, ml.transpose(H)), ml.inv(S))
        dx = ml.matvec(K, innov)
        self.x = [a + b for a, b in zip(self.x, dx)]
        self.x[2] = wrap(self.x[2])
        I_KH = ml.sub(ml.eye(5), ml.matmul(K, H))
        # dạng Joseph để giữ P đối xứng, xác định dương
        self.P = ml.sym(ml.add(ml.matmul(ml.matmul(I_KH, self.P), ml.transpose(I_KH)), ml.matmul(ml.matmul(K, R), ml.transpose(K))))
        self.accepted += 1
        return True, d2

    def update_odom(self, v, w, r_v, r_w, gate=None):
        return self.update(["v", "w"], [v, w], [[r_v, 0.0], [0.0, r_w]], gate)

    def update_gyro(self, w, r_w, gate=None):
        return self.update(["w"], [w], [[r_w]], gate)

    def update_position(self, x, y, r_x, r_y=None, gate=None):
        return self.update(["x", "y"], [x, y], [[r_x, 0.0], [0.0, r_x if r_y is None else r_y]], gate)

    def pos_sigma(self):
        return math.sqrt(self.P[0][0] + self.P[1][1])

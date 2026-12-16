"""LAB-04-01 — tham khảo: hiệu chuẩn UMBmark (bậc nhất), áp dụng hiệu chuẩn, covariance từ số đo. Chỉ thư viện chuẩn."""
import math


def centroid(errors):
    n = len(errors)
    return (sum(e[0] for e in errors) / n, sum(e[1] for e in errors) / n)


def umbmark(cw_errors, ccw_errors, L, b_nom):
    """Ước lượng (E_d, E_b) từ sai số vị trí cuối hình vuông cạnh L chạy CW và CCW (danh sách (ex, ey, ...)).
    Bậc nhất: x_ccw = 2L(e+ψ), x_cw = 2L(e−ψ);  e = (π/2)(1/E_b − 1);  ψ = κL, κ = 2(E_d−1)/((1+E_d) b_thật)."""
    xcw, _ = centroid(cw_errors)
    xccw, _ = centroid(ccw_errors)
    e = (xccw + xcw) / (4.0 * L)
    psi = (xccw - xcw) / (4.0 * L)
    Eb = 1.0 / (1.0 + 2.0 * e / math.pi)
    b_act = Eb * b_nom
    u = psi * b_act / (2.0 * L)
    Ed = (1.0 + u) / (1.0 - u)
    return Ed, Eb


def apply_calibration(Ed, Eb, b_nom):
    """(scale_trái, scale_phải, b_cal): nhân gia tăng odom bánh trái/phải và dùng vệt bánh hiệu chuẩn."""
    sl = 2.0 / (1.0 + Ed)
    return sl, Ed * sl, Eb * b_nom


def effective_track(delta_r, delta_l, theta_true):
    """Vệt bánh hiệu dụng của skid-steer: (Δr − Δl)/θ_thật (θ lấy từ IMU/la bàn hoặc mốc ngoài)."""
    return (delta_r - delta_l) / theta_true


def scale_factor(measured, actual):
    """Hệ số sửa quãng đường: thật/đo."""
    return actual / measured


def drift_percent(rms_error, distance):
    return 100.0 * rms_error / distance


def fit_variance_growth(distances, errors):
    """Mô hình bước ngẫu nhiên σ² = q·d: ước lượng q = mean(e²/d) (đơn vị [e]²/m); trả q."""
    return sum(e * e / d for d, e in zip(distances, errors)) / len(errors)


def covariance_at(d, q_xx, q_yy, q_yawyaw):
    """Hiệp phương sai chéo tại quãng đường d: diag(q_xx·d, q_yy·d, q_yawyaw·d)."""
    return [[q_xx * d, 0.0, 0.0], [0.0, q_yy * d, 0.0], [0.0, 0.0, q_yawyaw * d]]


def calibrate(run, L, b_nom, iterations=5, runs_per_direction=1):
    """Hiệu chuẩn lặp: mỗi vòng chạy lại hình vuông CW/CCW với hiệu chuẩn hiện tại, ước lượng phần dư (E_d, E_b) bậc nhất
    và cộng dồn vào hiệu chuẩn. run(direction, cal) → (ex, ey, eyaw). Trả cal = (scale_trái, scale_phải, b_cal)."""
    sl, sr, b = 1.0, 1.0, b_nom
    for _ in range(iterations):
        cal = (sl, sr, b)
        cw = [run(-1, cal) for _ in range(runs_per_direction)]
        ccw = [run(+1, cal) for _ in range(runs_per_direction)]
        Ed, Eb = umbmark(cw, ccw, L, b)
        dl, dr, db = apply_calibration(Ed, Eb, b)
        sl, sr, b = sl * dl, sr * dr, db
    return sl, sr, b

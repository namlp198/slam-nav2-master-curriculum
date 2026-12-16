"""LAB-04-04 — tham khảo: WGS84, ECEF, ENU, UTM (Krüger), cánh tay đòn anten, chỉ số chất lượng GNSS. Chỉ thư viện chuẩn."""
import math

A = 6378137.0
F = 1.0 / 298.257223563
E2 = F * (2.0 - F)
K0 = 0.9996


def geodetic_to_ecef(lat, lon, h):
    """Độ, độ, mét → (X, Y, Z) mét."""
    p, l = math.radians(lat), math.radians(lon)
    n = A / math.sqrt(1.0 - E2 * math.sin(p) ** 2)
    return ((n + h) * math.cos(p) * math.cos(l), (n + h) * math.cos(p) * math.sin(l), (n * (1.0 - E2) + h) * math.sin(p))


def ecef_to_geodetic(x, y, z):
    lon = math.atan2(y, x)
    p = math.hypot(x, y)
    lat = math.atan2(z, p * (1.0 - E2))
    h = 0.0
    for _ in range(10):
        n = A / math.sqrt(1.0 - E2 * math.sin(lat) ** 2)
        h = p / math.cos(lat) - n if abs(math.cos(lat)) > 1e-9 else abs(z) / abs(math.sin(lat)) - n * (1 - E2)
        lat_new = math.atan2(z, p * (1.0 - E2 * n / (n + h)))
        if abs(lat_new - lat) < 1e-14:
            lat = lat_new
            break
        lat = lat_new
    return math.degrees(lat), math.degrees(lon), h


def _enu_matrix(lat, lon):
    p, l = math.radians(lat), math.radians(lon)
    sp, cp, sl, cl = math.sin(p), math.cos(p), math.sin(l), math.cos(l)
    return [[-sl, cl, 0.0], [-sp * cl, -sp * sl, cp], [cp * cl, cp * sl, sp]]


def ecef_to_enu(ecef, ref):
    """ref = (lat, lon, h) của gốc ENU."""
    r = geodetic_to_ecef(*ref)
    d = [ecef[i] - r[i] for i in range(3)]
    m = _enu_matrix(ref[0], ref[1])
    return tuple(sum(m[i][j] * d[j] for j in range(3)) for i in range(3))


def enu_to_ecef(enu, ref):
    r = geodetic_to_ecef(*ref)
    m = _enu_matrix(ref[0], ref[1])
    return tuple(r[j] + sum(m[i][j] * enu[i] for i in range(3)) for j in range(3))


def geodetic_to_enu(lat, lon, h, ref):
    return ecef_to_enu(geodetic_to_ecef(lat, lon, h), ref)


def enu_to_geodetic(enu, ref):
    return ecef_to_geodetic(*enu_to_ecef(enu, ref))


# ---------- UTM (Krüger, bậc 6) ----------
_N = F / (2.0 - F)
_n = _N
_AA = A / (1 + _n) * (1 + _n ** 2 / 4 + _n ** 4 / 64 + _n ** 6 / 256)
_ALPHA = [
    _n / 2 - 2 * _n ** 2 / 3 + 5 * _n ** 3 / 16 + 41 * _n ** 4 / 180 - 127 * _n ** 5 / 288 + 7891 * _n ** 6 / 37800,
    13 * _n ** 2 / 48 - 3 * _n ** 3 / 5 + 557 * _n ** 4 / 1440 + 281 * _n ** 5 / 630 - 1983433 * _n ** 6 / 1935360,
    61 * _n ** 3 / 240 - 103 * _n ** 4 / 140 + 15061 * _n ** 5 / 26880 + 167603 * _n ** 6 / 181440,
    49561 * _n ** 4 / 161280 - 179 * _n ** 5 / 168 + 6601661 * _n ** 6 / 7257600,
    34729 * _n ** 5 / 80640 - 3418889 * _n ** 6 / 1995840,
    212378941 * _n ** 6 / 319334400,
]
_BETA = [
    _n / 2 - 2 * _n ** 2 / 3 + 37 * _n ** 3 / 96 - _n ** 4 / 360 - 81 * _n ** 5 / 512 + 96199 * _n ** 6 / 604800,
    _n ** 2 / 48 + _n ** 3 / 15 - 437 * _n ** 4 / 1440 + 46 * _n ** 5 / 105 - 1118711 * _n ** 6 / 3870720,
    17 * _n ** 3 / 480 - 37 * _n ** 4 / 840 - 209 * _n ** 5 / 4480 + 5569 * _n ** 6 / 90720,
    4397 * _n ** 4 / 161280 - 11 * _n ** 5 / 504 - 830251 * _n ** 6 / 7257600,
    4583 * _n ** 5 / 161280 - 108847 * _n ** 6 / 3991680,
    20648693 * _n ** 6 / 638668800,
]
_DELTA = [
    2 * _n - 2 * _n ** 2 / 3 - 2 * _n ** 3 + 116 * _n ** 4 / 45 + 26 * _n ** 5 / 45 - 2854 * _n ** 6 / 675,
    7 * _n ** 2 / 3 - 8 * _n ** 3 / 5 - 227 * _n ** 4 / 45 + 2704 * _n ** 5 / 315 + 2323 * _n ** 6 / 945,
    56 * _n ** 3 / 15 - 136 * _n ** 4 / 35 - 1262 * _n ** 5 / 105 + 73814 * _n ** 6 / 2835,
    4279 * _n ** 4 / 630 - 332 * _n ** 5 / 35 - 399572 * _n ** 6 / 14175,
    4174 * _n ** 5 / 315 - 144838 * _n ** 6 / 6237,
    601676 * _n ** 6 / 22275,
]


def utm_zone(lon):
    """Số múi UTM 1..60 cho kinh độ (độ, -180..180)."""
    return int(math.floor((lon + 180.0) / 6.0)) % 60 + 1


def utm_central_meridian(zone):
    return -183.0 + 6.0 * zone


def geodetic_to_utm(lat, lon, zone=None):
    """→ (zone, 'N'|'S', easting, northing) mét."""
    if zone is None:
        zone = utm_zone(lon)
    phi = math.radians(lat)
    lam = math.radians(lon - utm_central_meridian(zone))
    e = math.sqrt(E2)
    c = 2 * math.sqrt(_n) / (1 + _n)
    t = math.sinh(math.atanh(math.sin(phi)) - c * math.atanh(c * math.sin(phi)))
    xi_p = math.atan2(t, math.cos(lam))
    eta_p = math.atanh(math.sin(lam) / math.sqrt(1 + t * t))
    xi = xi_p + sum(_ALPHA[j] * math.sin(2 * (j + 1) * xi_p) * math.cosh(2 * (j + 1) * eta_p) for j in range(6))
    eta = eta_p + sum(_ALPHA[j] * math.cos(2 * (j + 1) * xi_p) * math.sinh(2 * (j + 1) * eta_p) for j in range(6))
    easting = 500000.0 + K0 * _AA * eta
    northing = K0 * _AA * xi + (0.0 if lat >= 0 else 10000000.0)
    return zone, ("N" if lat >= 0 else "S"), easting, northing


def utm_to_geodetic(zone, hemisphere, easting, northing):
    xi = (northing - (0.0 if hemisphere == "N" else 10000000.0)) / (K0 * _AA)
    eta = (easting - 500000.0) / (K0 * _AA)
    xi_p = xi - sum(_BETA[j] * math.sin(2 * (j + 1) * xi) * math.cosh(2 * (j + 1) * eta) for j in range(6))
    eta_p = eta - sum(_BETA[j] * math.cos(2 * (j + 1) * xi) * math.sinh(2 * (j + 1) * eta) for j in range(6))
    chi = math.asin(math.sin(xi_p) / math.cosh(eta_p))
    phi = chi + sum(_DELTA[j] * math.sin(2 * (j + 1) * chi) for j in range(6))
    lam = math.atan2(math.sinh(eta_p), math.cos(xi_p))
    return math.degrees(phi), utm_central_meridian(zone) + math.degrees(lam)


# ---------- độ cao ----------
def orthometric_to_ellipsoidal(h_msl, geoid_undulation):
    """h = H + N."""
    return h_msl + geoid_undulation


def ellipsoidal_to_orthometric(h_ell, geoid_undulation):
    return h_ell - geoid_undulation


# ---------- cánh tay đòn anten ----------
def rot_zyx(yaw, pitch, roll):
    """Ma trận xoay body→ENU từ yaw (quanh Z), pitch (quanh Y), roll (quanh X), radian."""
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    return [[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
            [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
            [-sp, cp * sr, cp * cr]]


def antenna_to_base(antenna_enu, R, lever_body):
    """Vị trí base = anten − R · lever (lever: vector base→anten trong khung body)."""
    return tuple(antenna_enu[i] - sum(R[i][j] * lever_body[j] for j in range(3)) for i in range(3))


def tilt_error(lever_z, tilt_deg):
    """Sai số ngang do nghiêng khi bỏ qua cánh tay đòn đứng: lever_z·sin(tilt)."""
    return lever_z * math.sin(math.radians(tilt_deg))


# ---------- chất lượng ----------
def hdop_to_sigma(hdop, uere=3.0):
    """σ ngang xấp xỉ = HDOP · UERE (mét)."""
    return hdop * uere


def horizontal_sigma(sx, sy):
    """Độ lệch chuẩn ngang 1 chiều tương đương sqrt((sx²+sy²)/2) và dạng cầu sqrt(sx²+sy²) (drms)."""
    return math.sqrt(sx * sx + sy * sy)


def covariance_from_fix(fix_type, sigma_reported, floor=None):
    """Phương sai ngang dùng cho fusion: lấy σ báo cáo nhưng không nhỏ hơn sàn theo loại fix.
    Sàn (m): rtk_fixed 0.02, rtk_float 0.3, dgps 1.0, standalone 3.0. fix 'none' → None."""
    floors = {"rtk_fixed": 0.02, "rtk_float": 0.3, "dgps": 1.0, "standalone": 3.0}
    if fix_type == "none":
        return None
    if floor is not None:
        floors = floor
    s = max(sigma_reported, floors[fix_type])
    return s * s

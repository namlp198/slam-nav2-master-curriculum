"""LAB-02-08: lời giải tham khảo (chỉ xem sau khi bạn đã tự làm). Biến ξ = (ωx, ωy, ωz, tx, ty, tz)."""
import mini_linalg as ml

LABELS = ['rx', 'ry', 'rz', 'tx', 'ty', 'tz']


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def hessian6(points, normals):
    """H = AᵀA với hàng a_i = [(p_i × n_i)ᵀ, n_iᵀ] (bài 1.7 mục 4.6, bài 2.5 mục 4.8)."""
    H = [[0.0] * 6 for _ in range(6)]
    for p, n in zip(points, normals):
        a = list(_cross(p, n)) + list(n)
        for i in range(6):
            for j in range(6):
                H[i][j] += a[i] * a[j]
    return H


def normalize_hessian(H, L):
    """Đổi biến ξ' = (L·ω, t) để quay và tịnh tiến cùng đơn vị mét: H' = D⁻¹ H D⁻¹ với D = diag(L,L,L,1,1,1)."""
    d = [1.0 / L] * 3 + [1.0] * 3
    return [[H[i][j] * d[i] * d[j] for j in range(6)] for i in range(6)]


def eig6(H):
    return ml.eig_sym(H)


def degenerate_directions(H, L, tau):
    """Danh sách (λ/λ_max, vector riêng trong biến chưa chuẩn hóa) có λ/λ_max < tau (tính trên H chuẩn hóa)."""
    Hn = normalize_hessian(H, L)
    vals, vecs = eig6(Hn)
    out = []
    for k in range(6):
        if vals[k] / vals[0] < tau:
            vn = [vecs[r][k] for r in range(6)]
            v = [vn[r] * (1.0 / L if r < 3 else 1.0) for r in range(6)]       # ξ = D⁻¹ ξ'
            s = sum(x * x for x in v) ** 0.5
            out.append((vals[k] / vals[0], [x / s for x in v]))
    return out


def describe_direction(v):
    """Nhãn của thành phần lớn nhất: 'rx','ry','rz','tx','ty','tz'."""
    return LABELS[max(range(6), key=lambda i: abs(v[i]))]


def residual_after_shift(points, normals, shift):
    """Phần dư điểm–mặt phẳng khi dịch scan một vector `shift`: r_i = n_i · shift."""
    return [sum(a * b for a, b in zip(n, shift)) for n in normals]


def truncated_solve(H, b, L, tau):
    """Giải H δ = b bằng giả nghịch đảo cắt các hướng λ/λ_max < tau (trong biến chuẩn hóa). Hướng suy biến → 0."""
    Hn = normalize_hessian(H, L)
    d = [1.0 / L] * 3 + [1.0] * 3
    bn = [b[i] * d[i] for i in range(6)]
    vals, vecs = eig6(Hn)
    dn = [0.0] * 6
    for k in range(6):
        if vals[k] / vals[0] >= tau:
            vk = [vecs[r][k] for r in range(6)]
            c = sum(vk[r] * bn[r] for r in range(6)) / vals[k]
            for r in range(6):
                dn[r] += c * vk[r]
    return [dn[i] * d[i] for i in range(6)]


def inflate_covariance(H, sigma2, L, tau, big):
    """Σ = σ² Σ_{quan sát được} (1/λ) v vᵀ + big · Σ_{suy biến} v vᵀ (trong biến chuẩn hóa), rồi đổi về ξ."""
    Hn = normalize_hessian(H, L)
    vals, vecs = eig6(Hn)
    S = [[0.0] * 6 for _ in range(6)]
    for k in range(6):
        vk = [vecs[r][k] for r in range(6)]
        w = sigma2 / vals[k] if vals[k] / vals[0] >= tau else big
        for i in range(6):
            for j in range(6):
                S[i][j] += w * vk[i] * vk[j]
    d = [1.0 / L] * 3 + [1.0] * 3
    return [[S[i][j] * d[i] * d[j] for j in range(6)] for i in range(6)]

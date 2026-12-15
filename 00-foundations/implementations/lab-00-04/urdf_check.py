#!/usr/bin/env python3
"""LAB-00-04: kiểm tra URDF (đã xuất từ xacro) mà không cần ROS.

  xacro my_robot.urdf.xacro > my_robot.urdf
  python3 urdf_check.py my_robot.urdf --require base_link lidar_link imu_link gnss_link

Kiểm tra: tên link duy nhất; mọi joint trỏ tới link tồn tại; mỗi link tối đa một cha; đúng một gốc; không vòng;
mọi frame yêu cầu nằm trong cây và tới được từ base_link; frame *_optical_frame có phép quay chuẩn REP-103;
tên frame chữ thường/gạch dưới. In biến đổi base_link -> frame (cho khớp fixed) để đối chiếu với tf2_echo.
Mã thoát 0 nếu đạt, 1 nếu có lỗi."""
import argparse, math, re, sys
import xml.etree.ElementTree as ET

def rpy_matrix(r, p, y):
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    return [[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
            [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
            [-sp, cp * sr, cp * cr]]

def compose(A, B):
    """A, B = (R, t). Trả A ∘ B."""
    (Ra, ta), (Rb, tb) = A, B
    R = [[sum(Ra[i][k] * Rb[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    t = [sum(Ra[i][k] * tb[k] for k in range(3)) + ta[i] for i in range(3)]
    return R, t

def matrix_rpy(R):
    p = math.asin(max(-1.0, min(1.0, -R[2][0])))
    if abs(R[2][0]) < 1 - 1e-9: return math.atan2(R[2][1], R[2][2]), p, math.atan2(R[1][0], R[0][0])
    return 0.0, p, math.atan2(-R[0][1], R[1][1])

def floats(s, n=3):
    v = [float(x) for x in (s or "0 0 0").split()]
    if len(v) != n: raise ValueError(f"cần {n} số, có '{s}'")
    return v

def load(path):
    root = ET.parse(path).getroot()
    if root.tag != "robot": raise ValueError("gốc XML không phải <robot>")
    links = [l.get("name") for l in root.findall("link")]
    joints = []
    for j in root.findall("joint"):
        o = j.find("origin")
        joints.append(dict(name=j.get("name"), type=j.get("type"), parent=j.find("parent").get("link"),
                           child=j.find("child").get("link"),
                           xyz=floats(o.get("xyz") if o is not None else None),
                           rpy=floats(o.get("rpy") if o is not None else None)))
    return links, joints

def check(path, required, tol=1e-6):
    errors, warns, info = [], [], []
    links, joints = load(path)
    dup = {l for l in links if links.count(l) > 1}
    if dup: errors.append(f"link trùng tên: {sorted(dup)}")
    ls = set(links)
    parent = {}
    for j in joints:
        for end in ("parent", "child"):
            if j[end] not in ls: errors.append(f"joint {j['name']}: {end} '{j[end]}' không tồn tại")
        if j["child"] in parent: errors.append(f"link '{j['child']}' có nhiều hơn một cha ({parent[j['child']]['parent']}, {j['parent']})")
        parent[j["child"]] = j
    roots = [l for l in ls if l not in parent]
    if len(roots) != 1: errors.append(f"cần đúng một gốc, có {len(roots)}: {sorted(roots)}")
    for l in ls:                                              # phát hiện vòng
        seen, c = set(), l
        while c in parent:
            if c in seen: errors.append(f"vòng trong cây tại '{c}'"); break
            seen.add(c); c = parent[c]["parent"]
    for l in ls:
        if not re.fullmatch(r"[a-z][a-z0-9_]*", l): warns.append(f"tên frame '{l}' không theo quy ước chữ thường_gạch_dưới")
    if "base_link" not in ls: errors.append("thiếu link 'base_link' (REP-105)")

    def tf_to_base(frame):
        chain, c = [], frame
        while c != "base_link":
            if c not in parent: return None
            chain.append(parent[c]); c = parent[c]["parent"]
        T = (rpy_matrix(0, 0, 0), [0.0, 0.0, 0.0])
        for j in reversed(chain):
            if j["type"] not in ("fixed", None): return "dynamic"
            T = compose(T, (rpy_matrix(*j["rpy"]), j["xyz"]))
        return T

    for f in required:
        if f not in ls: errors.append(f"thiếu frame yêu cầu '{f}'"); continue
        T = tf_to_base(f)
        if T is None: errors.append(f"frame '{f}' không tới được từ base_link")
        elif T == "dynamic": info.append(f"{f}: nối với base_link qua khớp động")
        else:
            r, p, y = matrix_rpy(T[0]); t = T[1]
            info.append(f"base_link -> {f}: xyz=({t[0]:.3f}, {t[1]:.3f}, {t[2]:.3f}) rpy=({r:.3f}, {p:.3f}, {y:.3f})")
    for l in sorted(ls):
        if l.endswith("_optical_frame") and l in parent:
            j = parent[l]; R = rpy_matrix(*j["rpy"]); R0 = rpy_matrix(-math.pi / 2, 0, -math.pi / 2)
            if max(abs(R[a][b] - R0[a][b]) for a in range(3) for b in range(3)) > 1e-6:
                errors.append(f"{l}: rpy {j['rpy']} khác (-π/2, 0, -π/2) so với frame cha (REP-103, camera quang học)")
    return errors, warns, info

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urdf"); ap.add_argument("--require", nargs="*", default=["base_link"])
    a = ap.parse_args()
    try: errors, warns, info = check(a.urdf, a.require)
    except (ET.ParseError, ValueError, OSError) as e: print(f"[FAIL] không đọc được URDF: {e}"); return 1
    for s in info: print("[INFO]", s)
    for s in warns: print("[WARN]", s)
    for s in errors: print("[FAIL]", s)
    print("KẾT QUẢ:", "ĐẠT" if not errors else f"{len(errors)} lỗi")
    return 0 if not errors else 1

if __name__ == "__main__": sys.exit(main())

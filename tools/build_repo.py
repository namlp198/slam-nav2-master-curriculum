#!/usr/bin/env python3
"""Dựng repo từ CURRICULUM.md: tách module, sinh khung bài học/lab, track, capstone, template."""
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
SRC = ROOT / "CURRICULUM.md"
text = SRC.read_text(encoding="utf-8")
lines = text.split("\n")

MODULES = {
    "M00": "00-foundations",
    "M01": "01-estimation-slam-math",
    "M02": "02-lidar-visual-lio",
    "M03": "03-nav2",
    "M04": "04-localization-fusion",
    "M05": "05-advanced-navigation",
    "M06": "06-system-integration",
    "M07": "07-product-development",
}
EXTRA_DIRS = {
    "00-foundations": ["lessons", "labs", "notes"],
    "01-estimation-slam-math": ["lessons", "labs", "implementations", "notes"],
    "02-lidar-visual-lio": ["lessons", "labs", "experiments", "configs"],
    "03-nav2": ["lessons", "labs", "configurations", "behavior-trees", "motion-adapter"],
    "04-localization-fusion": ["lessons", "labs", "configurations", "gnss-policy"],
    "05-advanced-navigation": ["lessons", "labs", "terrain", "missions"],
    "06-system-integration": ["lessons", "labs", "deployment", "diagnostics", "ci"],
    "07-product-development": ["lessons", "labs", "architecture", "api", "testing", "operations"],
}
TRACKS = {
    "T1": "t1-safety",
    "T2": "t2-hardware-compute",
    "T3": "t3-evaluation",
    "T4": "t4-capstone-milestones",
}


def slug(s: str) -> str:
    s = s.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s[:60].strip("-")


def short_title(desc: str, limit: int = 70) -> str:
    d = desc.split(";")[0].strip().rstrip(".")
    if len(d) <= limit:
        return d
    cut = d[:limit].rsplit(" ", 1)[0]
    return cut + "…"


def section(start_re: str, stop_re: str):
    """Trả về các dòng từ dòng khớp start_re đến trước dòng khớp stop_re."""
    start = None
    for i, ln in enumerate(lines):
        if start is None and re.match(start_re, ln):
            start = i
            continue
        if start is not None and re.match(stop_re, ln):
            return lines[start:i]
    return lines[start:] if start is not None else []


def trim(block):
    b = list(block)
    while b and b[-1].strip() in ("", "---"):
        b.pop()
    return b


HAND_MAINTAINED_DIRS = ("platform", "templates", "datasets", "references", "gnss-policy")
HAND_MAINTAINED_FILES = ("hazard-log-template.md",)


def is_hand_maintained(path: Path) -> bool:
    rel = path.relative_to(ROOT)
    if rel.as_posix() in ("README.md", "CHANGELOG.md", "LEARNING-ROADMAP.md", "capstone/requirements/README.md"):
        return True
    return path.name in HAND_MAINTAINED_FILES or any(p in HAND_MAINTAINED_DIRS for p in rel.parts)


def write(path: Path, content: str):
    """Ghi tệp. Không ghi đè bài học/lab đã được viết tay (không còn dấu 'khung (cần viết')
    và không ghi đè các tệp duy trì bằng tay đã tồn tại."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and is_hand_maintained(path):
        return
    if path.exists() and path.parent.name in ("lessons", "labs"):
        if "khung (cần viết" not in path.read_text(encoding="utf-8"):
            print("Giữ nguyên (đã viết tay):", path)
            return
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


LESSON_TPL = """# Bài {num} — {title}

> **Module:** {module} · **Trạng thái:** khung (cần viết nội dung chi tiết)
> **Tham chiếu giáo trình:** [CURRICULUM.md](../../CURRICULUM.md), mục {num}

## Phạm vi (lấy từ giáo trình)

{scope}

## 1. Phát biểu vấn đề

_Vấn đề thực tế mà bài này giải quyết. Vì sao robot cần nó?_

## 2. Mục tiêu học tập

- [ ] _…_

## 3. Kiến thức tiên quyết

_Liệt kê bài/module cần học trước._

## 4. Giải thích toán học hoặc thuật toán

_Định nghĩa, suy dẫn, ví dụ số._

## 5. Kiến trúc hệ thống và luồng dữ liệu

_Sơ đồ, topic, TF, thông điệp._

## 6. Các phương trình và giả định chính

| Phương trình / giả định | Ý nghĩa | Khi nào vi phạm |
|---|---|---|
| | | |

## 7. Cân nhắc theo nền tảng

| Profile | Điểm khác biệt |
|---|---|
| P-DD | |
| P-SS | |
| P-AK | |
| P-OM | |
| P-LG | |

## 8. Tham chiếu mã nguồn

_Repository, nhánh, commit, đường gọi đã lần theo._

## 9. Chế độ lỗi và cách gỡ lỗi

_Triệu chứng → nguyên nhân có thể → cách kiểm tra._

## 10. Tóm tắt và câu hỏi kiểm tra kiến thức

1. _…_
"""

LAB_TPL = """# {lab_id} — {title}

> **Module:** {module} · **Loại:** {kind} · **Trạng thái:** khung (cần viết chi tiết)

## 1. Mục tiêu

{desc}

## 2. Platform Profile và phiên bản sử dụng

| Mục | Giá trị |
|---|---|
| Platform Profile | _P-DD / P-SS / P-AK / P-OM / P-LG_ |
| Chế độ Thực thi | _Mode H / Mode S_ |
| Ubuntu / ROS 2 | |
| Nav2 / Gazebo | |
| Gói bên thứ ba (repo, nhánh, commit) | |

## 3. Điều kiện phần cứng và phần mềm

- _…_

## 4. Hướng dẫn thiết lập

```bash
# lệnh thiết lập
```

## 5. Dữ liệu đầu vào

_Dataset hoặc bag, nguồn, giấy phép._

## 6. Các bước thực hiện

1. _…_

## 7. Kết quả kỳ vọng

_Hình, số liệu, hành vi mong đợi._

## 8. Tiêu chí đo

| Chỉ số | Phương pháp | Ngưỡng | Kết quả |
|---|---|---|---|
| | | | |

## 9. Lỗi thường gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| | | |

## 10. Sản phẩm nộp

- [ ] Mã nguồn / cấu hình
- [ ] Báo cáo ngắn (kết quả, phân tích lỗi)
- [ ] Dữ liệu thô / bag
"""

# ---------- Tách module, sinh lesson/lab ----------
stats = {"modules": 0, "lessons": 0, "labs": 0}
for mid, folder in MODULES.items():
    block = trim(section(rf"^## {mid} ", r"^#{1,2} (?!#)"))
    if not block:
        print("Không tìm thấy", mid)
        continue
    stats["modules"] += 1
    mdir = ROOT / folder
    for d in EXTRA_DIRS[folder]:
        (mdir / d).mkdir(parents=True, exist_ok=True)
        if not any((mdir / d).iterdir()):
            (mdir / d / ".gitkeep").touch()
    body = "\n".join(block)
    header = (
        f"<!-- Tệp này được tách từ CURRICULUM.md. Chỉnh nội dung gốc ở CURRICULUM.md -->\n\n"
    )
    write(mdir / "README.md", header + body)

    # Lessons: các tiêu đề "#### x.y Tên"
    i = 0
    while i < len(block):
        m = re.match(r"^#### (\d+\.\d+) (.+)$", block[i])
        if m:
            num, title = m.group(1), m.group(2).strip()
            j = i + 1
            scope = []
            while j < len(block) and not re.match(r"^#{2,4} ", block[j]):
                scope.append(block[j])
                j += 1
            scope_txt = "\n".join(trim(scope)).strip() or "_(không có mục chi tiết)_"
            fname = f"{num}-{slug(title)}.md"
            write(
                mdir / "lessons" / fname,
                LESSON_TPL.format(num=num, title=title, module=mid, scope=scope_txt),
            )
            (mdir / "lessons" / ".gitkeep").unlink(missing_ok=True)
            stats["lessons"] += 1
            i = j
        else:
            i += 1

    # Labs
    for ln in block:
        m = re.match(r"^- \*\*(LAB-\d\d-\d\d)([^:*]*):\*\* (.+)$", ln)
        if m:
            lab_id, flag, desc = m.group(1), m.group(2).strip(), m.group(3).strip()
            kind = "Theo nền tảng [P]" if "[P]" in flag else ("Mở rộng ☆" if "☆" in flag else "Lõi")
            write(
                mdir / "labs" / f"{lab_id}.md",
                LAB_TPL.format(lab_id=lab_id, title=short_title(desc), module=mid, kind=kind, desc=desc),
            )
            (mdir / "labs" / ".gitkeep").unlink(missing_ok=True)
            stats["labs"] += 1

# ---------- Tracks ----------
for tid, folder in TRACKS.items():
    block = trim(section(rf"^## {tid} ", r"^#{1,2} (?!#)"))
    tdir = ROOT / "tracks" / folder
    tdir.mkdir(parents=True, exist_ok=True)
    if block:
        write(
            tdir / "README.md",
            "<!-- Tách từ CURRICULUM.md -->\n\n" + "\n".join(block),
        )
    (tdir / ".gitkeep").touch()

# ---------- Nội dung capstone ----------
cap_arch = trim(section(r"^## 7\.2 ", r"^## 7\.3 "))
cap_layers = trim(section(r"^## 7\.3 ", r"^## 7\.4 "))
cap_rule = trim(section(r"^## 7\.4 ", r"^## 7\.5 "))
cap_tests = trim(section(r"^## 7\.5 ", r"^# 8\."))
trace = trim(section(r"^# 8\. ", r"^# 9\."))
platform_sel = trim(section(r"^## 7\.1 ", r"^## 7\.2 "))

write(ROOT / "capstone" / "architecture" / "logical-architecture.md",
      "# Kiến trúc logic capstone\n\n" + "\n".join(platform_sel) + "\n\n" + "\n".join(cap_arch)
      + "\n\n" + "\n".join(cap_layers) + "\n\n" + "\n".join(cap_rule))
write(ROOT / "capstone" / "test-plans" / "acceptance-tests.md",
      "# Kế hoạch kiểm thử nghiệm thu capstone\n\n" + "\n".join(cap_tests))
write(ROOT / "capstone" / "traceability.md", "\n".join(trace))
write(ROOT / "capstone" / "requirements" / "README.md", """# Yêu cầu capstone

Mỗi yêu cầu có ID dạng `REQ-<NHÓM>-<SỐ>` và phải liên kết tới thiết kế, mã nguồn và kiểm thử nghiệm thu.

| Nhóm | Ý nghĩa |
|---|---|
| LOC | Định vị |
| NAV | Điều hướng |
| MAP | Lập bản đồ |
| SAF | An toàn |
| MOT | Giao diện chuyển động |
| MIS | Nhiệm vụ |
| SYS | Hệ thống / triển khai |
| UI | Mission Control |

## Bảng yêu cầu

| ID | Phát biểu (đo được) | Nguồn | Thiết kế | Mã nguồn | Kiểm thử (CAP-xxx) | Trạng thái |
|---|---|---|---|---|---|---|
| REQ-LOC-001 | _Sai số định vị trong nhà phân vị 95 ≤ `<TBD>` m_ | | | | CAP-002 | |
""")
for d in ["adr", "implementation", "test-results"]:
    (ROOT / "capstone" / d).mkdir(parents=True, exist_ok=True)
    (ROOT / "capstone" / d / ".gitkeep").touch()

# ---------- Platform ----------
write(ROOT / "platform" / "profile-sheet.md", """# Phiếu Platform Profile

> Điền ngay từ tuần 1 (M00). Cập nhật phiên bản khi phần cứng đổi.

| Mục | Giá trị |
|---|---|
| Tên robot / mã | |
| Profile chính | _P-DD / P-SS / P-AK / P-OM / P-LG_ |
| Profile phụ (so sánh) | |
| Giao diện lệnh chuyển động (topic/API, đơn vị, tần số, timeout) | |
| Vận tốc tối đa: dọc / ngang / góc | |
| Gia tốc tối đa | |
| Bán kính quay tối thiểu | |
| Độ dốc / độ cao bậc tối đa | |
| Footprint (đa giác, m) | |
| Khoảng sáng gầm / thân | |
| Cảm biến + vị trí lắp + FOV + vùng mù | |
| Nguồn odometry + sai số kỳ vọng | |
| Máy tính (CPU/GPU/RAM/công suất) | |
| An toàn: E-stop, scanner/bumper, dừng bảo vệ NSX | |
| Môi trường vận hành (trong/ngoài, địa hình, ánh sáng, thời tiết) | |
""")
write(ROOT / "platform" / "profile.yaml", """# Platform Profile đọc được bằng máy (xem profile-sheet.md)
schema_version: 1
name: my_robot
profile: P-DD            # P-DD | P-SS | P-AK | P-OM | P-LG
motion_interface:
  type: cmd_vel          # cmd_vel | vendor_api | can
  topic: /cmd_vel
  rate_hz: 20
  timeout_ms: 300
limits:
  max_vx: 0.0            # m/s
  max_vy: 0.0            # m/s (0 nếu non-holonomic)
  max_wz: 0.0            # rad/s
  max_ax: 0.0            # m/s^2
  min_turn_radius: 0.0   # m (0 nếu quay tại chỗ được)
  max_slope_deg: 0.0
  max_step_height_m: 0.0
footprint: [[0.3, 0.2], [0.3, -0.2], [-0.3, -0.2], [-0.3, 0.2]]
sensors: []              # liệt kê: tên, loại, frame, extrinsic, rate
odometry:
  source: wheel          # wheel | track | leg | lio
compute:
  board: ""
  cpu_cores: 0
  ram_mb: 0
safety:
  hardware_estop: true
  scanner: false
""")
for d in ["urdf", "calibration"]:
    (ROOT / "platform" / d).mkdir(parents=True, exist_ok=True)
    (ROOT / "platform" / d / ".gitkeep").touch()

# ---------- Mẫu / template ----------
write(ROOT / "templates" / "lesson-template.md", LESSON_TPL.format(
    num="X.Y", title="Tên bài", module="M0X", scope="_Chép phạm vi từ giáo trình._"
).replace("../../CURRICULUM.md", "../CURRICULUM.md"))
write(ROOT / "templates" / "lab-template.md", LAB_TPL.format(
    lab_id="LAB-XX-YY", title="Tên lab", module="M0X", kind="Lõi", desc="_Mục tiêu._"))
write(ROOT / "templates" / "source-analysis-template.md", """# Phân tích mã nguồn — <tên dự án>

> Repo / nhánh / commit: _…_ · Ngày: _…_ · Profile liên quan: _…_

| # | Câu hỏi | Trả lời (kèm đường gọi / tệp:dòng đã kiểm chứng) |
|---|---|---|
| 1 | Dự án giải quyết vấn đề gì? | |
| 2 | Giả định về cảm biến, chuyển động, môi trường, nền tảng? | |
| 3 | Module chính và luồng thực thi? | |
| 4 | Đầu vào, đầu ra, giao diện? | |
| 5 | Thuật toán được cài đặt? | |
| 6 | Trạng thái được biểu diễn thế nào? | |
| 7 | Lỗi và điều kiện suy giảm được xử lý ra sao? | |
| 8 | Chi phí tính toán trên phần cứng đích? | |
| 9 | Phần nào tái sử dụng được cho robot của bạn? | |
| 10 | Cần đổi gì để dùng cho sản xuất? | |

**Lưu ý:** không chép README hoặc chú thích thay cho việc lần theo hành vi mã thực tế.
""")
write(ROOT / "templates" / "project-template.md", """# Dự án <Pxx> — <tên>

- **Platform Profile:** …
- **Module liên quan:** …

## 1. Yêu cầu và giả định (có ID)
## 2. Sơ đồ kiến trúc
## 3. Mã nguồn và hướng dẫn build
## 4. Cấu hình (ghim phiên bản)
## 5. Dữ liệu kiểm thử
## 6. Kết quả đo (chỉ số, phương pháp, dataset, số lần chạy, trung bình/phân tán/xấu nhất)
## 7. Hạn chế đã biết
## 8. Phân tích lỗi
## 9. Hướng dẫn tái lập
""")
write(ROOT / "tracks" / "t1-safety" / "hazard-log-template.md", """# Sổ mối nguy (Hazard Log)

> Bắt đầu ở M00, bổ sung sau mỗi module. Mức rủi ro = Mức nghiêm trọng × Khả năng xảy ra.

| ID | Module phát hiện | Mối nguy | Tình huống | Hậu quả | Nghiêm trọng (1–5) | Khả năng (1–5) | Biện pháp giảm thiểu | Chức năng an toàn | Kiểm chứng (CAP/LAB) | Rủi ro còn lại | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|---|---|
| HZ-001 | M00 | Va chạm người | Robot tiến vào vùng có người | Chấn thương | | | E-stop phần cứng; Collision Monitor | SF-001 | CAP-015 | | Mở |
""")
write(ROOT / "04-localization-fusion" / "gnss-policy" / "policy-template.md", """# Chính sách chất lượng GNSS — <robot>

> Thay mọi `<TBD>` bằng giá trị đo được. Xem CURRICULUM.md, mục 4.5.

| Trạng thái | Điều kiện vào | Hành vi fusion | Hành vi điều hướng |
|---|---|---|---|
| G0 Tốt | RTK Fixed, tuổi hiệu chỉnh < `<TBD>` s, σ < `<TBD>` m | | |
| G1 Suy giảm | RTK Float hoặc σ trong [`<TBD>`, `<TBD>`] m | | |
| G2 Kém | DGPS/standalone hoặc tuổi hiệu chỉnh > `<TBD>` s | | |
| G3 Mất | Không fix hoặc bị gating > `<TBD>` s | | |

## Ngân sách trôi

- Độ trôi odometry cục bộ đo được: `<TBD>` % (trên 100 m), dataset: `<TBD>`
- Dung sai ngang của tuyến: `<TBD>` m
- **Ngân sách trôi** = `<TBD>` m hoặc `<TBD>` s (ghi cách suy ra)

## Xử lý nhảy `map → odom` khi GNSS trở lại

- Chiến lược: _áp dụng ngay / làm mượt / chỉ khi đứng yên_
- Phản ứng của planner và controller: _…_
""")

# ---------- Thư mục còn lại ----------
for d in ["datasets", "references", "reports", "tools"]:
    (ROOT / d).mkdir(parents=True, exist_ok=True)
write(ROOT / "datasets" / "README.md", """# Danh mục dataset

Chỉ lưu danh mục và script tải ở đây; tệp lớn lưu ở nơi khác (NAS, bucket) và ghi đường dẫn.

| Tên | Loại cảm biến | Ground truth | Giấy phép | Nguồn | Dùng ở lab |
|---|---|---|---|---|---|
| | | | | | |
""")
write(ROOT / "references" / "README.md", "# Tài liệu tham khảo\n\nGhi tóm tắt, ghi chú đọc bài báo và liên kết. Xem Mục 11 trong CURRICULUM.md.")
(ROOT / "reports" / ".gitkeep").touch()
if not (ROOT / ".gitignore").exists():
    (ROOT / ".gitignore").write_text(
        "build/\ninstall/\nlog/\n*.bag\n*.mcap\n*.db3\ndatasets/**/raw/\n__pycache__/\n.venv/\n.DS_Store\n",
        encoding="utf-8",
    )
write(ROOT / "CHANGELOG.md", """# Nhật ký thay đổi

## 1.1 — 2026-12-15
- Bản tiếng Việt đầu tiên, đa nền tảng (xem CURRICULUM.md, mục 0.1).
- Dựng cấu trúc repo, khung bài học và lab sinh tự động từ CURRICULUM.md.

## 1.0
- Bản đầu tiên, tập trung capstone robot bốn chân.
""")

# ---------- Lộ trình + README gốc ----------
rows = []
for ln in section(r"^## 3\.1 ", r"^## 3\.2 "):
    if ln.startswith("| M0") or ln.startswith("| **Tổng"):
        rows.append(ln)
module_table = "\n".join(
    ["| Module | Chủ đề | Thời lượng | Tuần |", "|---|---|---:|---|"] + rows
)
write(ROOT / "LEARNING-ROADMAP.md", f"""# Lộ trình học 32 tuần

{module_table}

## Nhịp học mỗi tuần (15–20 giờ)

| Hoạt động | Tỉ lệ |
|---|---:|
| Lý thuyết và toán học | 20% |
| Đọc tài liệu và mã nguồn | 20% |
| Thực hành cài đặt | 35% |
| Kiểm thử và đo lường | 20% |
| Ghi chú và ôn tập | 5% |

## Quy trình cho mỗi chủ đề

1. Đọc tài liệu chính thức.
2. Vẽ kiến trúc và luồng dữ liệu.
3. Chạy bản tham chiếu trên dataset công khai.
4. Xem mã nguồn (dùng `templates/source-analysis-template.md`).
5. Tự tái hiện một phần nhỏ.
6. Chạy trên Platform Profile của bạn.
7. Kiểm thử trường hợp bình thường và lỗi.
8. Ghi số đo và kết luận vào `reports/`.

## Danh sách kiểm tra theo tuần

Sao chép bảng này vào `reports/progress.md` và đánh dấu khi xong.

| Tuần | Module | Việc chính | Xong |
|---|---|---|---|
| 1–3 | M00 | Platform Profile v1, URDF, cây TF, bag đầu tiên (CM0) | ☐ |
| 4–7 | M01 | Bộ lọc, ICP, pose graph, NEES/NIS (CM1) | ☐ |
| 8–12 | M02 | Driver cảm biến, LIO, ATE/RPE trên dữ liệu thật (CM2) | ☐ |
| 13–17 | M03 | Nav2 trên nền tảng, adapter, quãng đường dừng (CM3) | ☐ |
| 18–21 | M04 | Fusion, GNSS policy, drift budget (CM4) | ☐ |
| 22–25 | M05 | Lớp địa hình, mission FSM, tuyến ngoài trời (CM5) | ☐ |
| 26–29 | M06 | Triển khai, chẩn đoán, fault injection, CI (CM6) | ☐ |
| 30–32 | M07 | API, UI, nghiệm thu (CM7, CM8) | ☐ |
""")

write(ROOT / "README.md", f"""# SLAM & Nav2 Master Curriculum (tiếng Việt)

Giáo trình 32 tuần về SLAM, định vị, sensor fusion và điều hướng tự hành với ROS 2 Nav2, áp dụng cho **mọi lớp robot di động** (bánh vi sai, skid-steer/xích, Ackermann, omni/mecanum, robot chân).

- Phiên bản: **1.1** · Stack lõi: Ubuntu 22.04, ROS 2 Humble (lộ trình lên Jazzy), C++17, Python 3
- Tài liệu gốc đầy đủ: [CURRICULUM.md](CURRICULUM.md)
- Lộ trình theo tuần: [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)

## Bắt đầu

1. Đọc `CURRICULUM.md` mục 1–3 (tổng quan, Platform Profile, cấu trúc).
2. Điền [`platform/profile-sheet.md`](platform/profile-sheet.md) và [`platform/profile.yaml`](platform/profile.yaml).
3. Vào [`00-foundations/`](00-foundations/README.md) và làm theo thứ tự bài học và lab.
4. Sau mỗi module: nộp bằng chứng (ghi chú, phân tích mã nguồn, thí nghiệm, số đo, bài học lỗi) vào `reports/`, cập nhật sổ mối nguy ở `tracks/t1-safety/`.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `00-…07-…` | Một thư mục mỗi module: `README.md` (đề cương), `lessons/` (bài học), `labs/` (lab) và thư mục làm việc |
| `tracks/` | T1 An toàn, T2 Phần cứng và ngân sách tính toán, T3 Đánh giá, T4 Milestone capstone |
| `capstone/` | Yêu cầu, kiến trúc, kế hoạch và kết quả kiểm thử nghiệm thu, ma trận truy vết |
| `platform/` | Platform Profile của robot bạn |
| `templates/` | Mẫu bài học, lab, phân tích mã nguồn, dự án |
| `datasets/`, `references/`, `reports/` | Danh mục dữ liệu, tài liệu tham khảo, báo cáo |
| `tools/` | Script dựng repo từ `CURRICULUM.md` |

## Trạng thái nội dung

Repo gồm **{stats['modules']} module**, **{stats['lessons']} bài học** và **{stats['labs']} lab**. Hầu hết là khung sinh tự động từ `CURRICULUM.md` (phạm vi chủ đề đã điền sẵn); các tệp còn dòng `Trạng thái: khung` cần được viết chi tiết. Đã viết đầy đủ làm mẫu:

- `00-foundations/lessons/` — bài 0.2 (hình học 3D và nhóm Lie)
- `00-foundations/labs/LAB-00-01.md`

## Quy ước

- `CURRICULUM.md` là nguồn chuẩn. README của từng module được tách từ đó: chỉnh ở `CURRICULUM.md` rồi chạy `python3 tools/build_repo.py .` từ thư mục gốc để tái tạo README module, track và khung bài học/lab. Script không ghi đè bài học và lab đã viết tay (tệp không còn dòng "khung (cần viết").
- Mọi báo cáo ghi rõ: chỉ số, phương pháp, dataset, số lần chạy, Platform Profile và phiên bản phần mềm.
- Đặt tên tệp bằng chữ không dấu, dấu gạch ngang, chữ thường.
""")

print(stats)

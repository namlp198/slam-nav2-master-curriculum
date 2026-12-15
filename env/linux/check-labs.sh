#!/usr/bin/env bash
# Chạy test của hạ tầng lab và lời giải tham khảo M00 (không cần ROS). Dùng để kiểm tra môi trường Python.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
IMPL="$REPO_ROOT/00-foundations/implementations"
FAIL=0
run() { # run "mô tả" thư-mục PYTHONPATH tệp
  local d="$1" dir="$2" pp="$3" t="$4"
  if (cd "$dir" && PYTHONPATH="$pp" PYTHONDONTWRITEBYTECODE=1 python3 "$t" >/dev/null 2>&1); then ok "$d"; else warn "LỖI: $d"; FAIL=$((FAIL+1)); fi
}
run "LAB-00-02 (lời giải tham khảo)" "$IMPL/lab-00-02" "$IMPL/reference/lab-00-02" test_rot.py
run "LAB-00-03 (lời giải tham khảo)" "$IMPL/lab-00-03" "$IMPL/reference/lab-00-03" test_deadreck.py
run "LAB-00-04 (urdf_check)"         "$IMPL/lab-00-04" "$IMPL/lab-00-04" test_urdf_check.py
run "LAB-00-06 (audit_core)"         "$IMPL/lab-00-06" "$IMPL/lab-00-06" test_audit_core.py
[[ $FAIL -eq 0 ]] && ok "Mọi kiểm tra lab đạt." || { warn "$FAIL mục lỗi"; exit 1; }

#!/usr/bin/env bash
# Dựng toàn bộ môi trường thực hành trên Ubuntu 24.04 (ROS 2 Jazzy, mặc định) hoặc 22.04 (Humble, tương thích ngược).
# Dùng trong WSL2 (Windows) hoặc Ubuntu gốc/VM.
#
#   bash env/linux/bootstrap.sh [--flavor desktop|base] [--sim] [--no-ros] [--workspace DIR] [--domain-id N]
#
# Chạy lại nhiều lần an toàn (idempotent).
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$DIR/common.sh"

export ROS_FLAVOR=desktop WITH_SIM=0
NO_ROS=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --flavor)     export ROS_FLAVOR="$2"; shift 2 ;;
    --sim)        export WITH_SIM=1; shift ;;
    --no-ros)     NO_ROS=1; shift ;;
    --workspace)  export WS_DIR="$2"; shift 2 ;;
    --domain-id)  export DOMAIN_ID="$2"; shift 2 ;;
    -h|--help)    sed -n '2,8p' "${BASH_SOURCE[0]}"; exit 0 ;;
    *) die "Tham số không hợp lệ: $1" ;;
  esac
done
[[ "$ROS_FLAVOR" =~ ^(desktop|base)$ ]] || die "--flavor phải là desktop hoặc base"

detect_distro
is_wsl && info "Đang chạy trong WSL." || info "Đang chạy trên Ubuntu gốc/VM."
[[ "$ROS_DISTRO" == "jazzy" ]] || warn "Giáo trình mặc định dùng Jazzy; bạn đang dùng $ROS_DISTRO (chỉ nên dùng khi BSP/SDK bắt buộc, xem CURRICULUM.md mục 10.1)."

bash "$DIR/01-base.sh"
if [[ $NO_ROS -eq 0 ]]; then
  bash "$DIR/02-ros2.sh"
  bash "$DIR/03-nav2-slam.sh"
fi
bash "$DIR/04-workspace.sh"

ok "Hoàn tất. Mở terminal mới rồi chạy: bash ~/curriculum/env/linux/verify.sh"

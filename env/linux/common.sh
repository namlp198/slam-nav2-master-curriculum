#!/usr/bin/env bash
# Hàm dùng chung cho các script môi trường. Được `source` bởi các script khác, không chạy trực tiếp.

if [[ -t 1 ]]; then
  C_INFO=$'\033[1;34m'; C_OK=$'\033[1;32m'; C_WARN=$'\033[1;33m'; C_ERR=$'\033[1;31m'; C_OFF=$'\033[0m'
else
  C_INFO=""; C_OK=""; C_WARN=""; C_ERR=""; C_OFF=""
fi
info() { echo "${C_INFO}[INFO]${C_OFF} $*"; }
ok()   { echo "${C_OK}[ OK ]${C_OFF} $*"; }
warn() { echo "${C_WARN}[WARN]${C_OFF} $*" >&2; }
die()  { echo "${C_ERR}[FAIL]${C_OFF} $*" >&2; exit 1; }

# Thư mục gốc repo = hai cấp trên env/linux
ENV_LINUX_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$ENV_LINUX_DIR/../.." && pwd)"

# Phát hiện bản phân phối: Ubuntu 24.04 -> Jazzy (mặc định của giáo trình), 22.04 -> Humble (tương thích ngược)
detect_distro() {
  [[ -r /etc/os-release ]] || die "Không đọc được /etc/os-release"
  # shellcheck disable=SC1091
  . /etc/os-release
  [[ "${ID:-}" == "ubuntu" ]] || die "Chỉ hỗ trợ Ubuntu (phát hiện: ${ID:-unknown})."
  UBUNTU_CODENAME_DETECTED="${VERSION_CODENAME:-}"
  case "$UBUNTU_CODENAME_DETECTED" in
    jammy) ROS_DISTRO_DETECTED=humble ;;
    noble) ROS_DISTRO_DETECTED=jazzy ;;
    *) die "Ubuntu '$UBUNTU_CODENAME_DETECTED' chưa được hỗ trợ. Dùng 22.04 (jammy) hoặc 24.04 (noble)." ;;
  esac
  ROS_DISTRO="${ROS_DISTRO:-$ROS_DISTRO_DETECTED}"
  export ROS_DISTRO UBUNTU_CODENAME_DETECTED
}

is_wsl() { grep -qiE "microsoft|wsl" /proc/version 2>/dev/null; }

# sudo chỉ khi không phải root
SUDO=""
[[ $EUID -ne 0 ]] && SUDO="sudo"

apt_update_once() {
  if [[ -z "${_APT_UPDATED:-}" ]]; then $SUDO apt-get update -y; _APT_UPDATED=1; fi
}

apt_install() {
  apt_update_once
  DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y --no-install-recommends "$@"
}

# Cài từng gói tùy chọn; gói không tồn tại trong kho chỉ cảnh báo, không làm hỏng cả quá trình.
apt_install_optional() {
  apt_update_once
  local p
  for p in "$@"; do
    if apt-cache show "$p" >/dev/null 2>&1; then
      DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y --no-install-recommends "$p" \
        || warn "Cài $p thất bại, bỏ qua."
    else
      warn "Gói $p không có trong kho cho ${ROS_DISTRO:-?}, bỏ qua."
    fi
  done
}

#!/usr/bin/env bash
# Bước 1: công cụ build, thư viện toán/C++ dùng cho M00–M02 (Eigen, GoogleTest, Ceres, PCL...), Python khoa học.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"

info "Bước 1/4: gói nền tảng"
apt_install ca-certificates curl gnupg lsb-release software-properties-common locales \
  build-essential cmake ninja-build git pkg-config gdb \
  libeigen3-dev libgtest-dev libgmock-dev libgoogle-glog-dev libgflags-dev libyaml-cpp-dev \
  libceres-dev libpcl-dev libopencv-dev \
  python3-pip python3-venv python3-numpy python3-scipy python3-matplotlib python3-yaml \
  graphviz unzip jq htop

# Locale UTF-8 (ROS 2 yêu cầu)
if ! locale -a | grep -qi "en_US.utf8"; then
  $SUDO locale-gen en_US en_US.UTF-8
  $SUDO update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
fi

# Công cụ đánh giá quỹ đạo ATE/RPE cho track T3 (cài theo người dùng, không đụng Python hệ thống)
if ! command -v evo_ape >/dev/null 2>&1; then
  # Ubuntu 24.04 chặn "pip install --user" (PEP 668) nên cài trong một venv riêng rồi liên kết lệnh ra ~/.local/bin
  if python3 -m venv "$HOME/.venvs/evo" && "$HOME/.venvs/evo/bin/pip" install --quiet evo; then
    mkdir -p "$HOME/.local/bin"
    for t in evo evo_ape evo_rpe evo_traj evo_res evo_fig evo_config; do
      ln -sfn "$HOME/.venvs/evo/bin/$t" "$HOME/.local/bin/$t"
    done
  else
    warn "Không cài được evo (có thể cài sau: python3 -m venv ~/.venvs/evo && ~/.venvs/evo/bin/pip install evo)."
  fi
fi
ok "Gói nền tảng xong."

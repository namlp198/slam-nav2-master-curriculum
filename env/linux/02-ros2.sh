#!/usr/bin/env bash
# Bước 2: ROS 2 (Humble trên 22.04, Jazzy trên 24.04) từ kho apt chính thức.
# Biến: ROS_FLAVOR=desktop|base (mặc định desktop; WSLg cần desktop để dùng RViz2/rqt)
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
detect_distro
ROS_FLAVOR="${ROS_FLAVOR:-desktop}"

info "Bước 2/4: ROS 2 $ROS_DISTRO ($ROS_FLAVOR) trên Ubuntu $UBUNTU_CODENAME_DETECTED"

if [[ ! -f /usr/share/keyrings/ros-archive-keyring.gpg ]]; then
  $SUDO add-apt-repository -y universe
  $SUDO curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
    -o /usr/share/keyrings/ros-archive-keyring.gpg
fi
ARCH="$(dpkg --print-architecture)"
echo "deb [arch=$ARCH signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $UBUNTU_CODENAME_DETECTED main" \
  | $SUDO tee /etc/apt/sources.list.d/ros2.list >/dev/null
_APT_UPDATED=""   # buộc update lại sau khi thêm kho

apt_install "ros-$ROS_DISTRO-$ROS_FLAVOR" ros-dev-tools

# rosdep
if [[ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]]; then
  $SUDO rosdep init || warn "rosdep init lỗi (có thể đã tồn tại)."
fi
rosdep update || warn "rosdep update lỗi (mạng?). Chạy lại sau: rosdep update"
ok "ROS 2 $ROS_DISTRO đã cài."

#!/usr/bin/env bash
# Bước 4: workspace colcon, liên kết tới repo, cấu hình ~/.bashrc (idempotent).
# Biến: WS_DIR (mặc định ~/slam_ws), DOMAIN_ID (mặc định 42)
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
detect_distro
WS_DIR="${WS_DIR:-$HOME/slam_ws}"
DOMAIN_ID="${DOMAIN_ID:-42}"

info "Bước 4/4: workspace $WS_DIR"
mkdir -p "$WS_DIR/src" "$HOME/labs"
ln -sfn "$REPO_ROOT" "$HOME/curriculum"

# Cảnh báo hiệu năng khi repo nằm trên ổ Windows
case "$REPO_ROOT" in
  /mnt/*) warn "Repo nằm trên ổ Windows ($REPO_ROOT): đọc/ghi qua /mnt chậm. Code thực hành nên đặt ở ~/labs hoặc $WS_DIR (dùng new-lab.sh)." ;;
esac

MARK_BEGIN="# >>> slam-nav2-curriculum >>>"
MARK_END="# <<< slam-nav2-curriculum <<<"
if ! grep -qF "$MARK_BEGIN" "$HOME/.bashrc"; then
  cat >> "$HOME/.bashrc" <<RC

$MARK_BEGIN
source /opt/ros/$ROS_DISTRO/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"
export ROS_DOMAIN_ID=$DOMAIN_ID
export RCUTILS_COLORIZED_OUTPUT=1
export PATH="\$HOME/.local/bin:\$PATH"
command -v register-python-argcomplete3 >/dev/null 2>&1 && eval "\$(register-python-argcomplete3 ros2)" 2>/dev/null
[ -f /usr/share/colcon_argcomplete/hook/colcon-argcomplete.bash ] && source /usr/share/colcon_argcomplete/hook/colcon-argcomplete.bash
# Nếu RViz2/Gazebo lỗi đồ họa trong WSL, bỏ chú thích dòng sau:
# export LIBGL_ALWAYS_SOFTWARE=1
$MARK_END
RC
  ok "Đã ghi cấu hình vào ~/.bashrc"
else
  ok "~/.bashrc đã có cấu hình (bỏ qua)."
fi
ok "Workspace sẵn sàng. Mở terminal mới (hoặc: source ~/.bashrc)."

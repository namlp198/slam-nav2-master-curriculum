#!/usr/bin/env bash
# Kiểm tra môi trường: công cụ build, ROS 2, Nav2, đồ họa; biên dịch + chạy thử Eigen/GoogleTest.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
detect_distro
[[ -f /opt/ros/$ROS_DISTRO/setup.bash ]] && { set +u; . /opt/ros/$ROS_DISTRO/setup.bash; set -u; }

FAIL=0
check() { # check "mô tả" lệnh...
  local d="$1"; shift
  if "$@" >/dev/null 2>&1; then ok "$d"; else warn "THIẾU/LỖI: $d"; FAIL=$((FAIL+1)); fi
}

info "Hệ thống: $(. /etc/os-release; echo "$PRETTY_NAME") | WSL=$(is_wsl && echo có || echo không)"
check "g++ >= 11"            bash -c 'test "$(g++ -dumpversion | cut -d. -f1)" -ge 11'
check "cmake"                 command -v cmake
check "Eigen3 (header)"       test -f /usr/include/eigen3/Eigen/Dense
check "GoogleTest"            bash -c 'test -f /usr/include/gtest/gtest.h'
check "Python 3 + numpy"      python3 -c "import numpy, scipy, matplotlib"
check "evo (ATE/RPE)"         bash -c 'command -v evo_ape || test -x ~/.local/bin/evo_ape'
check "ros2 CLI"              command -v ros2
check "colcon"                command -v colcon
check "rosdep"                command -v rosdep
check "Nav2 bringup"          bash -c "ros2 pkg prefix nav2_bringup"
check "SLAM Toolbox"          bash -c "ros2 pkg prefix slam_toolbox"
check "robot_localization"    bash -c "ros2 pkg prefix robot_localization"
check "rosbag2 MCAP"          bash -c "ros2 pkg prefix rosbag2_storage_mcap"
check "xacro / check_urdf"    bash -c "command -v xacro && command -v check_urdf"
check "tf2_tools (view_frames)" bash -c "ros2 pkg prefix tf2_tools"

# Biên dịch thử Eigen + GoogleTest (tương tự LAB-00-01)
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
cat > "$T/CMakeLists.txt" <<'CM'
cmake_minimum_required(VERSION 3.16)
project(smoke CXX)
set(CMAKE_CXX_STANDARD 17)
find_package(Eigen3 REQUIRED NO_MODULE)
find_package(GTest REQUIRED)
add_executable(t t.cpp)
target_link_libraries(t Eigen3::Eigen GTest::gtest_main)
CM
cat > "$T/t.cpp" <<'CPP'
#include <gtest/gtest.h>
#include <Eigen/Dense>
TEST(Smoke, RotationIsOrthogonal) {
  Eigen::Matrix3d R = Eigen::AngleAxisd(M_PI/2, Eigen::Vector3d::UnitZ()).toRotationMatrix();
  EXPECT_NEAR((R.transpose()*R - Eigen::Matrix3d::Identity()).norm(), 0.0, 1e-12);
  Eigen::Vector3d p = R * Eigen::Vector3d(1,0,0);
  EXPECT_NEAR(p.y(), 1.0, 1e-12);
}
CPP
if (cd "$T" && cmake -S . -B b -G Ninja >/dev/null && cmake --build b >/dev/null && ./b/t >/dev/null); then
  ok "Biên dịch và chạy thử Eigen + GoogleTest"
else warn "Biên dịch thử Eigen/GoogleTest thất bại"; FAIL=$((FAIL+1)); fi

# Giao tiếp ROS 2 cục bộ: talker -> listener
if command -v ros2 >/dev/null 2>&1; then
  if timeout 20 bash -c 'ros2 run demo_nodes_cpp talker >/dev/null 2>&1 & P=$!; sleep 3; ros2 topic list | grep -q /chatter; R=$?; kill $P 2>/dev/null; exit $R'; then
    ok "ROS 2 pub/sub cục bộ (/chatter)"
  else warn "Không thấy /chatter (thiếu demo_nodes_cpp hoặc DDS lỗi; cài ros-$ROS_DISTRO-desktop)"; FAIL=$((FAIL+1)); fi
fi

# Đồ họa (RViz2/rqt) qua WSLg
if [[ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]]; then ok "Có DISPLAY/WAYLAND (WSLg) — RViz2 chạy được"
else warn "Không có DISPLAY: RViz2/rqt không mở được. Trên Windows 10 cần WSL cập nhật (wsl --update) và Windows build ≥ 19044."; fi

echo
if [[ $FAIL -eq 0 ]]; then ok "Môi trường sẵn sàng."; else warn "$FAIL mục chưa đạt. Xem env/README.md, mục Xử lý sự cố."; exit 1; fi

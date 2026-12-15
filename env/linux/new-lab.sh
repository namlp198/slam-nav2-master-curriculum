#!/usr/bin/env bash
# Tạo khung thực hành cho một lab, đặt trong hệ tệp Linux (nhanh) thay vì ổ /mnt của Windows.
#
#   bash new-lab.sh <tên-lab> [cpp|ros-cpp|ros-py]
#     cpp      CMake + Eigen + GoogleTest (ví dụ LAB-00-01)      -> ~/labs/<tên>
#     ros-cpp  gói ament_cmake trong ~/slam_ws/src/<tên>
#     ros-py   gói ament_python trong ~/slam_ws/src/<tên>
#
# Ví dụ:  bash new-lab.sh p01_transforms cpp
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
NAME="${1:-}"; KIND="${2:-cpp}"
[[ -n "$NAME" ]] || die "Thiếu tên lab. Ví dụ: new-lab.sh p01_transforms cpp"
[[ "$NAME" =~ ^[a-z][a-z0-9_]*$ ]] || die "Tên chỉ gồm chữ thường, số, gạch dưới (yêu cầu của gói ROS 2)."
WS_DIR="${WS_DIR:-$HOME/slam_ws}"

case "$KIND" in
  cpp)
    D="$HOME/labs/$NAME"; [[ ! -e "$D" ]] || die "$D đã tồn tại."
    mkdir -p "$D"/{include/$NAME,src,test}
    cat > "$D/CMakeLists.txt" <<CM
cmake_minimum_required(VERSION 3.16)
project($NAME CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

find_package(Eigen3 3.3 REQUIRED NO_MODULE)
find_package(GTest REQUIRED)

add_library($NAME src/$NAME.cpp)
target_include_directories($NAME PUBLIC include)
target_link_libraries($NAME PUBLIC Eigen3::Eigen)

enable_testing()
add_executable(test_$NAME test/test_$NAME.cpp)
target_link_libraries(test_$NAME $NAME GTest::gtest_main)
add_test(NAME test_$NAME COMMAND test_$NAME)
CM
    cat > "$D/include/$NAME/$NAME.hpp" <<HPP
#pragma once
#include <Eigen/Dense>
namespace $NAME {
// TODO: khai báo API của lab
Eigen::Matrix3d rotZ(double rad);
}  // namespace $NAME
HPP
    cat > "$D/src/$NAME.cpp" <<CPP
#include "$NAME/$NAME.hpp"
namespace $NAME {
Eigen::Matrix3d rotZ(double rad) {
  return Eigen::AngleAxisd(rad, Eigen::Vector3d::UnitZ()).toRotationMatrix();
}
}  // namespace $NAME
CPP
    cat > "$D/test/test_$NAME.cpp" <<CPP
#include <gtest/gtest.h>
#include "$NAME/$NAME.hpp"
TEST(${NAME}, RotZ90MapsXToY) {
  Eigen::Vector3d p = $NAME::rotZ(M_PI / 2) * Eigen::Vector3d::UnitX();
  EXPECT_NEAR(p.x(), 0.0, 1e-12);
  EXPECT_NEAR(p.y(), 1.0, 1e-12);
}
CPP
    printf 'build/\n' > "$D/.gitignore"
    ok "Đã tạo $D"
    echo "Build & test:  cd $D && cmake -S . -B build -G Ninja && cmake --build build && ctest --test-dir build --output-on-failure"
    ;;
  ros-cpp|ros-py)
    detect_distro
    [[ -f /opt/ros/$ROS_DISTRO/setup.bash ]] || die "Chưa cài ROS 2. Chạy bootstrap.sh trước."
    set +u; . /opt/ros/$ROS_DISTRO/setup.bash; set -u
    mkdir -p "$WS_DIR/src"; cd "$WS_DIR/src"
    [[ ! -e "$NAME" ]] || die "$WS_DIR/src/$NAME đã tồn tại."
    if [[ "$KIND" == "ros-cpp" ]]; then ros2 pkg create --build-type ament_cmake --license Apache-2.0 "$NAME"
    else ros2 pkg create --build-type ament_python --license Apache-2.0 "$NAME"; fi
    ok "Đã tạo $WS_DIR/src/$NAME"
    echo "Build:  cd $WS_DIR && colcon build --symlink-install --packages-select $NAME && source install/setup.bash"
    ;;
  *) die "Loại lab không hợp lệ: $KIND (cpp | ros-cpp | ros-py)" ;;
esac
echo "Khi xong, sao chép kết quả/ghi chú vào ~/curriculum/<module>/ (bag và build/ đã được .gitignore)."

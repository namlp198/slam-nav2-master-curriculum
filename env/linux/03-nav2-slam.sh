#!/usr/bin/env bash
# Bước 3: Nav2, SLAM Toolbox, robot_localization, ros2_control, rosbag2 MCAP, công cụ TF/URDF.
# Biến: WITH_SIM=1 để cài thêm mô phỏng (Gazebo + TurtleBot3) — nặng, tùy chọn.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
detect_distro
WITH_SIM="${WITH_SIM:-0}"
R="ros-$ROS_DISTRO"

info "Bước 3/4: Nav2, SLAM và công cụ cho các module M00–M07"
apt_install_optional \
  $R-navigation2 $R-nav2-bringup \
  $R-slam-toolbox $R-robot-localization \
  $R-ros2-control $R-ros2-controllers \
  $R-xacro $R-joint-state-publisher $R-joint-state-publisher-gui $R-robot-state-publisher \
  $R-tf2-tools $R-tf2-ros $R-tf2-eigen $R-urdfdom-py $R-urdf-launch \
  $R-rosbag2 $R-rosbag2-storage-mcap \
  $R-pcl-ros $R-pcl-conversions $R-laser-geometry \
  $R-imu-tools $R-diagnostics $R-rqt-tf-tree $R-rqt-graph \
  $R-foxglove-bridge $R-rmw-cyclonedds-cpp \
  liburdfdom-tools

if [[ "$WITH_SIM" == "1" ]]; then
  info "Cài mô phỏng (WITH_SIM=1)"
  if [[ "$ROS_DISTRO" == "humble" ]]; then
    apt_install_optional $R-gazebo-ros-pkgs $R-turtlebot3 $R-turtlebot3-simulations $R-turtlebot3-gazebo
  else
    # Jazzy dùng Gazebo (gz) thay Gazebo Classic
    apt_install_optional $R-ros-gz $R-turtlebot3 $R-turtlebot3-simulations
  fi
fi
ok "Nav2/SLAM xong."

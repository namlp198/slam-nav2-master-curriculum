# Môi trường thực hành (WSL2 / Ubuntu)

Bộ script dựng môi trường để chạy code của các bài học và lab: **Ubuntu 24.04 + ROS 2 Jazzy** (mặc định của giáo trình), kèm Nav2, SLAM Toolbox, robot_localization, ros2_control, rosbag2 (MCAP), Eigen, GoogleTest, Ceres, PCL, OpenCV và `evo` (ATE/RPE). Chạy lại nhiều lần an toàn.

```text
env/
├── windows/
│   ├── setup-wsl2.ps1     # Windows: cài WSL2 + Ubuntu-24.04, rồi gọi bootstrap trong WSL
│   └── open-wsl.ps1       # mở terminal WSL tại ~/labs
└── linux/
    ├── bootstrap.sh       # điều phối các bước 1–4 (dùng trực tiếp trên Ubuntu gốc/VM)
    ├── 01-base.sh         # build tools, Eigen, GTest, Ceres, PCL, Python khoa học, evo
    ├── 02-ros2.sh         # kho apt ROS 2 + ros-<distro>-desktop + rosdep
    ├── 03-nav2-slam.sh    # Nav2, SLAM Toolbox, robot_localization, ros2_control, rosbag2, TF/URDF
    ├── 04-workspace.sh    # ~/slam_ws, ~/labs, ~/curriculum, cấu hình ~/.bashrc
    ├── verify.sh          # kiểm tra môi trường + biên dịch thử Eigen/GTest + pub/sub ROS 2
    ├── new-lab.sh         # tạo khung thực hành cho một lab
    └── common.sh          # hàm dùng chung
```

## Cách 1 — Windows (WSL2)

Yêu cầu: Windows 10 build ≥ 19044 (có WSLg để chạy RViz2) hoặc Windows 11, ảo hóa bật trong BIOS, ≥ 16 GB RAM, ≥ 30 GB trống.

1. Mở PowerShell **với quyền Administrator** ở thư mục gốc repo và chạy:

```powershell
powershell -ExecutionPolicy Bypass -File .\env\windows\setup-wsl2.ps1
```

2. Nếu chưa có distro `Ubuntu-24.04`, script cài WSL2 + distro rồi dừng. Khởi động lại Windows nếu được yêu cầu, mở **Ubuntu 24.04** từ Start menu để tạo tài khoản Linux, rồi chạy lại lệnh trên. Lần chạy thứ hai sẽ cài ROS 2 và các gói (15–40 phút, hỏi mật khẩu sudo).

Tùy chọn:

| Tham số | Tác dụng |
|---|---|
| `-Distro Ubuntu-22.04` | Dùng distro khác (ROS 2 Humble, chỉ khi BSP/SDK bắt buộc). Mặc định `Ubuntu-24.04` |
| `-Flavor base` | Không cài RViz2/rqt (nhẹ hơn). Mặc định `desktop` |
| `-WithSim` | Cài thêm Gazebo + TurtleBot3 (nặng) |
| `-WriteWslConfig -MemoryGB 12 -Processors 6` | Ghi `%UserProfile%\.wslconfig` (sao lưu bản cũ) và `wsl --shutdown` |
| `-SkipBootstrap` | Chỉ cài WSL/distro |

> Máy có thể đã có distro `Ubuntu` khác tên hoặc phiên bản. Script **không đụng** distro đó; nó cài thêm `Ubuntu-24.04` song song. Nhiều distro có thể cùng tồn tại: chọn bằng `wsl -d <tên>`.

Mở terminal thực hành: `wsl -d Ubuntu-24.04` hoặc `.\env\windows\open-wsl.ps1`.

## Cách 2 — Ubuntu gốc / VM / bên trong WSL

```bash
bash env/linux/bootstrap.sh                 # mặc định: ROS 2 desktop
bash env/linux/bootstrap.sh --flavor base   # không RViz2
bash env/linux/bootstrap.sh --sim           # thêm Gazebo + TurtleBot3
bash env/linux/bootstrap.sh --no-ros        # chỉ build tools cho M00–M01 (không cần ROS)
```

Mở terminal mới rồi kiểm tra:

```bash
bash ~/curriculum/env/linux/verify.sh
```

`verify.sh` in `[ OK ]` hoặc `[WARN]` cho từng mục và trả mã thoát khác 0 nếu còn thiếu.

## Thực hành một lab

Đặt code thực hành trong hệ tệp **Linux** (`~/labs`, `~/slam_ws`), không đặt trong `/mnt/d/...` (chậm, build và git rất chậm). `new-lab.sh` tạo khung rồi bạn sao chép kết quả về repo.

```bash
# C++ + Eigen + GoogleTest (LAB-00-01, 00-02, các lab toán của M01)
bash ~/curriculum/env/linux/new-lab.sh p01_transforms cpp
cd ~/labs/p01_transforms && cmake -S . -B build -G Ninja && cmake --build build && ctest --test-dir build --output-on-failure

# Gói ROS 2 (LAB-00-04..06 và các lab Nav2)
bash ~/curriculum/env/linux/new-lab.sh my_robot_description ros-py
cd ~/slam_ws && colcon build --symlink-install --packages-select my_robot_description && source install/setup.bash
```

`~/curriculum` là liên kết tới repo này để đọc đề lab và chép kết quả (`ln -sfn`). Bag (`*.mcap`, `*.db3`) và `build/`, `install/`, `log/` đã nằm trong `.gitignore`.

## RViz2 và đồ họa trong WSL

WSLg (Windows 11, hoặc Windows 10 build ≥ 19044 sau `wsl --update`) cho phép chạy `rviz2`, `rqt` trực tiếp:

```bash
rviz2
```

Nếu lỗi đồ họa/OpenGL: bỏ chú thích `export LIBGL_ALWAYS_SOFTWARE=1` trong `~/.bashrc`. Với robot thật hoặc dữ liệu lớn, hãy dùng `foxglove_bridge` (đã cài) và Foxglove trên Windows thay cho RViz2.

## Xử lý sự cố

| Triệu chứng | Cách xử lý |
|---|---|
| `bash: bootstrap.sh: $'\r': command not found` | Tệp bị CRLF: `sed -i 's/\r$//' env/linux/*.sh` (repo đã có `.gitattributes` ép LF) |
| `wsl --install` báo thiếu ảo hóa | Bật Virtualization trong BIOS; bật "Virtual Machine Platform" |
| `apt` chậm/lỗi mạng trong WSL | Kiểm tra DNS/VPN; thử `sudo apt-get update` thủ công; chạy lại script |
| `rosdep update` lỗi | Mạng/VPN; chạy lại `rosdep update` sau |
| `ros2` không tìm thấy | Mở terminal mới (nạp `~/.bashrc`) hoặc `source /opt/ros/jazzy/setup.bash` |
| Node không thấy nhau giữa WSL và Windows | `ROS_DOMAIN_ID` khác nhau, hoặc mạng ảo hóa chặn multicast; thử `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp` |
| `verify.sh` báo thiếu `evo_ape` | `export PATH=$HOME/.local/bin:$PATH` hoặc `pip3 install --user evo` |
| Hết dung lượng đĩa WSL | `wsl --shutdown` rồi thu nhỏ VHDX (`Optimize-VHD`), hoặc xóa `build/` cũ |

## Ghi chú về phiên bản

Giáo trình mặc định dùng **Ubuntu 24.04 + ROS 2 Jazzy** vì Ubuntu 22.04 / Humble hết hỗ trợ vào tháng 5/2027. Trên Ubuntu 22.04, script vẫn phát hiện và cài **Humble**; chỉ dùng khi BSP/SDK phần cứng bắt buộc (xem [CURRICULUM.md](../CURRICULUM.md) mục 10.1). Phần cài đặt trên Jazzy chưa được tác giả chạy thử trọn vẹn: một số gói tùy chọn có thể không có, script sẽ cảnh báo và bỏ qua.

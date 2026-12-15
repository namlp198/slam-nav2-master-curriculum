<#
.SYNOPSIS
  Dựng môi trường thực hành trên Windows bằng WSL2 + Ubuntu 22.04 + ROS 2 Humble.

.DESCRIPTION
  1. Kiểm tra phiên bản Windows và WSL.
  2. Cài WSL2 và distro Ubuntu (nếu chưa có) — bước này cần quyền Administrator và có thể cần khởi động lại.
  3. Chạy env/linux/bootstrap.sh bên trong WSL (cài ROS 2, Nav2, SLAM, công cụ build).
  4. (Tùy chọn) ghi %UserProfile%\.wslconfig để giới hạn RAM/CPU.

  Chạy lại nhiều lần an toàn. Script KHÔNG tự đổi gì ngoài những việc nêu trên.

.PARAMETER Distro        Tên distro WSL. Mặc định Ubuntu-22.04 (khớp ROS 2 Humble của giáo trình).
.PARAMETER Flavor        desktop (có RViz2/rqt, mặc định) hoặc base.
.PARAMETER WithSim       Cài thêm Gazebo + TurtleBot3 (nặng).
.PARAMETER WriteWslConfig  Ghi .wslconfig (giữ bản sao lưu nếu đã có).
.PARAMETER MemoryGB      RAM tối đa cho WSL khi dùng -WriteWslConfig (mặc định 8).
.PARAMETER Processors    Số CPU tối đa cho WSL khi dùng -WriteWslConfig (mặc định 4).
.PARAMETER SkipBootstrap Chỉ cài WSL/distro, không chạy bootstrap Linux.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\env\windows\setup-wsl2.ps1
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\env\windows\setup-wsl2.ps1 -WithSim -WriteWslConfig -MemoryGB 12
#>
[CmdletBinding()]
param(
  [string]$Distro = 'Ubuntu-22.04',
  [ValidateSet('desktop','base')][string]$Flavor = 'desktop',
  [switch]$WithSim,
  [switch]$WriteWslConfig,
  [int]$MemoryGB = 8,
  [int]$Processors = 4,
  [switch]$SkipBootstrap
)
$ErrorActionPreference = 'Stop'

function Write-Step($m) { Write-Host "[INFO] $m" -ForegroundColor Cyan }
function Write-Ok($m)   { Write-Host "[ OK ] $m" -ForegroundColor Green }
function Write-Warn($m) { Write-Host "[WARN] $m" -ForegroundColor Yellow }

function Test-Admin {
  $p = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
  return $p.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

# wsl.exe xuất UTF-16: bỏ ký tự NUL để so khớp chuỗi.
function Get-WslDistros {
  $raw = & wsl.exe -l -q 2>$null
  if (-not $raw) { return @() }
  return @($raw | ForEach-Object { ($_ -replace "`0", '').Trim() } | Where-Object { $_ })
}

# 1. Kiểm tra Windows ---------------------------------------------------------
$build = [Environment]::OSVersion.Version.Build
Write-Step "Windows build $build"
if ($build -lt 19041) { throw "WSL2 cần Windows 10 build 19041 trở lên (hoặc Windows 11). Hãy cập nhật Windows." }
if ($build -lt 19044) { Write-Warn "Windows build < 19044: không có WSLg, RViz2/rqt sẽ không mở được (cần X server riêng)." }

if (-not (Get-Command wsl.exe -ErrorAction SilentlyContinue)) {
  throw "Không tìm thấy wsl.exe. Bật tính năng 'Windows Subsystem for Linux' và 'Virtual Machine Platform' rồi chạy lại."
}

# 2. Cài WSL2 + distro ---------------------------------------------------------
$distros = Get-WslDistros
if ($distros -notcontains $Distro) {
  Write-Step "Chưa có distro '$Distro'. Cài đặt (cần Administrator, có thể cần khởi động lại)."
  if (-not (Test-Admin)) {
    throw "Hãy mở PowerShell bằng 'Run as administrator' và chạy lại script để cài WSL/distro."
  }
  & wsl.exe --set-default-version 2
  & wsl.exe --install -d $Distro
  Write-Warn "Nếu Windows yêu cầu khởi động lại: hãy khởi động lại, mở '$Distro' từ Start menu để tạo tài khoản Linux, rồi chạy lại script này."
  Write-Warn "Nếu không cần khởi động lại: hoàn tất tạo tài khoản trong cửa sổ Ubuntu vừa mở, rồi chạy lại script này."
  return
}
Write-Ok "Đã có distro '$Distro'"

# Bảo đảm distro chạy WSL2
$verLine = (& wsl.exe -l -v 2>$null | ForEach-Object { ($_ -replace "`0", '') } | Where-Object { $_ -match [regex]::Escape($Distro) })
if ($verLine -match '\s1\s*$') {
  Write-Step "Chuyển '$Distro' sang WSL2"
  & wsl.exe --set-version $Distro 2
}
& wsl.exe --update 2>$null | Out-Null   # lấy WSLg/kernel mới nhất (bỏ qua nếu không đủ quyền/mạng)

# 3. .wslconfig (tùy chọn) ---------------------------------------------------
if ($WriteWslConfig) {
  $cfg = Join-Path $env:USERPROFILE '.wslconfig'
  if (Test-Path $cfg) {
    $bak = "$cfg.bak-$(Get-Date -Format yyyyMMdd-HHmmss)"
    Copy-Item $cfg $bak
    Write-Warn ".wslconfig đã tồn tại; sao lưu tại $bak"
  }
  @"
[wsl2]
memory=${MemoryGB}GB
processors=$Processors
swap=4GB
"@ | Set-Content -Path $cfg -Encoding ascii
  Write-Ok "Đã ghi $cfg"
  Write-Step "Áp dụng: wsl --shutdown (sẽ tắt mọi distro WSL)"
  & wsl.exe --shutdown
}

if ($SkipBootstrap) { Write-Ok "Bỏ qua bootstrap theo yêu cầu."; return }

# 4. Chạy bootstrap Linux trong WSL --------------------------------------------
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$wslRepo  = (& wsl.exe -d $Distro -e wslpath -a ($repoRoot -replace '\\','/')).Trim()
if (-not $wslRepo) { throw "Không đổi được đường dẫn sang WSL: $repoRoot" }
Write-Step "Repo trong WSL: $wslRepo"

$flags = @('--flavor', $Flavor)
if ($WithSim) { $flags += '--sim' }
# Chuỗi đơn dấu nháy để PowerShell không diễn giải \r và $; sed bỏ CR phòng khi git checkout trên Windows đổi sang CRLF.
$cmd = 'cd ''{0}'' && sed -i ''s/\r$//'' env/linux/*.sh && bash env/linux/bootstrap.sh {1}' -f $wslRepo, ($flags -join ' ')
Write-Step "Chạy bootstrap (sẽ hỏi mật khẩu sudo của Ubuntu; mất khoảng 15–40 phút)"
& wsl.exe -d $Distro -e bash -lc $cmd
if ($LASTEXITCODE -ne 0) { throw "Bootstrap thất bại (mã $LASTEXITCODE). Xem env/README.md, mục Xử lý sự cố." }

Write-Step "Kiểm tra môi trường"
& wsl.exe -d $Distro -e bash -lc "cd '$wslRepo' && bash env/linux/verify.sh"
if ($LASTEXITCODE -eq 0) { Write-Ok "Hoàn tất. Mở terminal Ubuntu (wsl -d $Distro) và bắt đầu thực hành." }
else { Write-Warn "Một số mục kiểm tra chưa đạt; xem thông báo ở trên." }

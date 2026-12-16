<#
.SYNOPSIS  Mở terminal WSL tại thư mục lab (~/labs) với môi trường ROS 2 đã nạp.
.PARAMETER Distro  Mặc định Ubuntu-24.04.
#>
param([string]$Distro = 'Ubuntu-24.04')
wsl.exe -d $Distro --cd '~/labs'

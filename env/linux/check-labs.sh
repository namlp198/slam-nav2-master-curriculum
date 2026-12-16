#!/usr/bin/env bash
# Chạy test của hạ tầng lab và lời giải tham khảo M00, M01, M02, M03, M04, M05 (không cần ROS). Dùng để kiểm tra môi trường Python.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/common.sh"
IMPL="$REPO_ROOT/00-foundations/implementations"
FAIL=0
run() { # run "mô tả" thư-mục PYTHONPATH tệp
  local d="$1" dir="$2" pp="$3" t="$4"
  if (cd "$dir" && PYTHONPATH="$pp" PYTHONDONTWRITEBYTECODE=1 python3 "$t" >/dev/null 2>&1); then ok "$d"; else warn "LỖI: $d"; FAIL=$((FAIL+1)); fi
}
run "LAB-00-02 (lời giải tham khảo)" "$IMPL/lab-00-02" "$IMPL/reference/lab-00-02" test_rot.py
run "LAB-00-03 (lời giải tham khảo)" "$IMPL/lab-00-03" "$IMPL/reference/lab-00-03" test_deadreck.py
run "LAB-00-04 (urdf_check)"         "$IMPL/lab-00-04" "$IMPL/lab-00-04" test_urdf_check.py
run "LAB-00-06 (audit_core)"         "$IMPL/lab-00-06" "$IMPL/lab-00-06" test_audit_core.py
M1="$REPO_ROOT/01-estimation-slam-math/implementations"
R1="$M1/reference"
run "LAB-01-01 (lời giải tham khảo)" "$M1/lab-01-01" "$R1/lab-01-01:$M1/common" test_grid.py
run "LAB-01-02 (lời giải tham khảo)" "$M1/lab-01-02" "$R1/lab-01-02:$M1/common" test_bayes.py
run "LAB-01-03 (lời giải tham khảo)" "$M1/lab-01-03" "$R1/lab-01-03:$M1/common" test_eskf.py
run "LAB-01-04 (lời giải tham khảo)" "$M1/lab-01-04" "$R1/lab-01-04:$M1/common" test_icp.py
run "LAB-01-05 (lời giải tham khảo)" "$M1/lab-01-05" "$R1/lab-01-05:$M1/common" test_posegraph.py
run "LAB-01-06 (lời giải tham khảo)" "$M1/lab-01-06" "$R1/lab-01-06:$R1/lab-01-05:$M1/common" test_ate.py
run "LAB-01-07 (lời giải tham khảo)" "$M1/lab-01-07" "$R1/lab-01-07:$M1/common" test_preint.py
M2="$REPO_ROOT/02-lidar-visual-lio/implementations"
R2="$M2/reference"
run "LAB-02-01 (lời giải tham khảo)" "$M2/lab-02-01" "$R2/lab-02-01:$M2/common:$M1/common" test_deskew.py
run "LAB-02-02 (lời giải tham khảo)" "$M2/lab-02-02" "$R2/lab-02-02:$M2/common:$M1/common" test_calib.py
run "LAB-02-04 (lời giải tham khảo)" "$M2/lab-02-04" "$R2/lab-02-04:$M2/common:$M1/common" test_traj_eval.py
run "LAB-02-05 (lời giải tham khảo)" "$M2/lab-02-05" "$R2/lab-02-05:$M2/common:$M1/common" test_li_calib.py
run "LAB-02-06 (lời giải tham khảo)" "$M2/lab-02-06" "$R2/lab-02-06:$M2/common:$M1/common" test_runtime_stats.py
run "LAB-02-07 (lời giải tham khảo)" "$M2/lab-02-07" "$R2/lab-02-07:$M2/common:$M1/common" test_selffilter.py
run "LAB-02-08 (lời giải tham khảo)" "$M2/lab-02-08" "$R2/lab-02-08:$M2/common:$M1/common" test_degeneracy.py
M3="$REPO_ROOT/03-nav2/implementations"
R3="$M3/reference"
run "LAB-03-04 (lời giải tham khảo)" "$M3/lab-03-04" "$R3/lab-03-04" test_costmap.py
run "LAB-03-05 (lời giải tham khảo)" "$M3/lab-03-05" "$R3/lab-03-05" test_nav_metrics.py
run "LAB-03-06 (lời giải tham khảo)" "$M3/lab-03-06" "$R3/lab-03-06" test_bt.py
run "LAB-03-07 (lời giải tham khảo)" "$M3/lab-03-07" "$R3/lab-03-07" test_monitor.py
run "LAB-03-09 (lời giải tham khảo)" "$M3/lab-03-09" "$R3/lab-03-09" test_adapter.py
M4="$REPO_ROOT/04-localization-fusion/implementations"
R4="$M4/reference"
run "LAB-04-01 (lời giải tham khảo)" "$M4/lab-04-01" "$R4/lab-04-01:$M1/common" test_odom_calib.py
run "LAB-04-02 (lời giải tham khảo)" "$M4/lab-04-02" "$R4/lab-04-02:$M1/common" test_ekf2d.py
run "LAB-04-03 (lời giải tham khảo)" "$M4/lab-04-03" "$R4/lab-04-03:$M1/common" test_mcl.py
run "LAB-04-04 (lời giải tham khảo)" "$M4/lab-04-04" "$R4/lab-04-04:$M1/common" test_geodesy.py
run "LAB-04-05 (lời giải tham khảo)" "$M4/lab-04-05" "$R4/lab-04-05:$M1/common" test_map_odom.py
run "LAB-04-06 (lời giải tham khảo)" "$M4/lab-04-06" "$R4/lab-04-06:$M1/common" test_tf_audit.py
run "LAB-04-07 (lời giải tham khảo)" "$M4/lab-04-07" "$R4/lab-04-07:$M1/common" test_gnss_policy.py
run "LAB-04-08 (lời giải tham khảo)" "$M4/lab-04-08" "$R4/lab-04-08:$M1/common" test_health_monitor.py
run "LAB-04-09 (lời giải tham khảo)" "$M4/lab-04-09" "$R4/lab-04-09:$M1/common" test_handover.py
M5="$REPO_ROOT/05-advanced-navigation/implementations"
R5="$M5/reference"
run "LAB-05-01 (lời giải tham khảo)" "$M5/lab-05-01" "$R5/lab-05-01" test_tracker.py
run "LAB-05-02 (lời giải tham khảo)" "$M5/lab-05-02" "$R5/lab-05-02" test_elevation_map.py
run "LAB-05-03 (lời giải tham khảo)" "$M5/lab-05-03" "$R5/lab-05-03" test_traversability.py
run "LAB-05-05 (lời giải tham khảo)" "$M5/lab-05-05" "$R5/lab-05-05" test_negative_obstacle.py
run "LAB-05-06 (lời giải tham khảo)" "$M5/lab-05-06" "$R5/lab-05-06" test_outdoor_e2e.py
run "LAB-05-07 (lời giải tham khảo)" "$M5/lab-05-07" "$R5/lab-05-07" test_mission_fsm.py
run "LAB-05-08 (lời giải tham khảo)" "$M5/lab-05-08" "$R5/lab-05-08" test_battery_mission.py
[[ $FAIL -eq 0 ]] && ok "Mọi kiểm tra lab đạt." || { warn "$FAIL mục lỗi"; exit 1; }

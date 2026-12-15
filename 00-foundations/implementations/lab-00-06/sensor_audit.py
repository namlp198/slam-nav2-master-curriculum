#!/usr/bin/env python3
"""LAB-00-06: kiểm tra một topic LaserScan: tần số, jitter, độ trễ stamp, đơn điệu, frame_id, QoS, TF.

  python3 sensor_audit.py --topic /scan --hz 10 --frame lidar_link --target odom --qos reliable --duration 10

--qos reliable|sensor : QoS của subscriber (reliable cố ý gây lệch với publisher BEST_EFFORT)
--target odom         : frame đích để thử tra TF tại header.stamp ('' để bỏ qua)
Mã thoát 0 nếu không có FAIL, 1 nếu có."""
import argparse, sys, time
import rclpy
from rclpy.utilities import remove_ros_args
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy, qos_profile_sensor_data
from rclpy.duration import Duration
from rclpy.time import Time
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, TransformListener, TransformException
import audit_core

REL = {ReliabilityPolicy.RELIABLE: 'reliable', ReliabilityPolicy.BEST_EFFORT: 'best_effort'}
DUR = {DurabilityPolicy.VOLATILE: 'volatile', DurabilityPolicy.TRANSIENT_LOCAL: 'transient_local'}
TF_SETTLE_S = 0.3        # chờ TF "đuổi kịp" dữ liệu trước khi tra; tránh báo lỗi giả do thứ tự nhận message

class Audit(Node):
    def __init__(self, a):
        super().__init__('sensor_audit'); self.a = a
        self.sub_rel = 'reliable' if a.qos == 'reliable' else 'best_effort'
        qos = (QoSProfile(reliability=ReliabilityPolicy.RELIABLE, history=HistoryPolicy.KEEP_LAST, depth=10)
               if a.qos == 'reliable' else qos_profile_sensor_data)
        self.samples = []; self.pending = []; self.tf_ok = 0; self.tf_fail = []
        self.buf = Buffer(); self.lst = TransformListener(self.buf, self)
        self.create_subscription(LaserScan, a.topic, self.cb, qos)

    def cb(self, m):
        now = self.get_clock().now().nanoseconds * 1e-9
        self.samples.append((now, m.header.stamp.sec + m.header.stamp.nanosec * 1e-9, m.header.frame_id))
        if self.a.target: self.pending.append((time.time() + TF_SETTLE_S, Time.from_msg(m.header.stamp), m.header.frame_id))

    def process_pending(self):
        while self.pending and self.pending[0][0] <= time.time():
            _, stamp, frame = self.pending.pop(0)
            try:
                self.buf.lookup_transform(self.a.target, frame, stamp, Duration(seconds=0.0)); self.tf_ok += 1
            except TransformException as e:
                self.tf_fail.append(str(e).split('\n')[0][:110])

    def qos_findings(self):
        out = []
        for p in self.get_publishers_info_by_topic(self.a.topic):
            pr, pd = REL[p.qos_profile.reliability], DUR[p.qos_profile.durability]
            ok, why = audit_core.compat(pr, self.sub_rel, pd, 'volatile')
            if ok: out.append(('INFO', 'QOS', f"publisher {p.node_name}: {pr}/{pd} tương thích với subscriber {self.sub_rel}"))
            else: out.append(('FAIL', 'QOS', f"publisher {p.node_name}: {pr}/{pd} -> KHÔNG KẾT NỐI: {why}"))
        if not out: out.append(('FAIL', 'NO_PUBLISHER', f"không có publisher nào trên {self.a.topic}"))
        return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--topic', default='/scan'); ap.add_argument('--hz', type=float, default=10.0)
    ap.add_argument('--frame', default='lidar_link'); ap.add_argument('--target', default='odom')
    ap.add_argument('--qos', choices=['reliable', 'sensor'], default='sensor'); ap.add_argument('--duration', type=float, default=10.0)
    a = ap.parse_args(remove_ros_args(sys.argv)[1:])
    rclpy.init(); n = Audit(a); end = time.time() + a.duration
    while rclpy.ok() and time.time() < end:
        rclpy.spin_once(n, timeout_sec=0.05); n.process_pending()
    time.sleep(TF_SETTLE_S); rclpy.spin_once(n, timeout_sec=0.05); n.process_pending()
    findings, m = audit_core.analyze(n.samples, a.hz, a.frame)
    if a.target and n.tf_fail:
        findings.append(('FAIL', 'TF', f"tra TF {a.target}<-{a.frame} tại header.stamp thất bại {len(n.tf_fail)}/{n.tf_ok + len(n.tf_fail)} lần: {n.tf_fail[0]}"))
    print(f"Topic {a.topic} | {a.duration:.0f}s | subscriber QoS: {n.sub_rel}")
    print(f"  Nhận {m.get('n', 0)} msg" + (f" | {m['rate_hz']:.2f} Hz | jitter {m['jitter_ms']:.1f} ms | trễ stamp {m['latency_ms']:.1f} ms" if m.get('n', 0) >= 3 else ""))
    allf = n.qos_findings() + findings
    for lvl, code, msg in allf: print(f"  [{lvl}] {code}: {msg}")
    fails = [x for x in allf if x[0] == 'FAIL']
    print('KẾT QUẢ:', 'ĐẠT' if not fails else f"{len(fails)} lỗi: " + ', '.join(c for _, c, _ in fails))
    n.destroy_node(); rclpy.try_shutdown()
    return 1 if fails else 0

if __name__ == '__main__': sys.exit(main())

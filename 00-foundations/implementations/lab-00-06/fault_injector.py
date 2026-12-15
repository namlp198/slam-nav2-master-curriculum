#!/usr/bin/env python3
"""LAB-00-06: giả lập một LiDAR 2D có thể chèn lỗi có chủ đích.

  python3 fault_injector.py --ros-args -p fault:=qos
Giá trị `fault`: none | qos | stamp_old | stamp_future | stamp_zero | frame | rate | jump
  none          LaserScan 10 Hz, frame lidar_link, stamp đúng, BEST_EFFORT (sensor data)
  qos           như none (publisher BEST_EFFORT) — lỗi nằm ở phía subscriber RELIABLE: dùng với sensor_audit.py --qos reliable
  stamp_old     stamp lùi 0.5 s (đồng hồ lệch)
  stamp_future  stamp tiến 2.0 s
  stamp_zero    stamp = 0
  frame         frame_id = 'laser' thay vì 'lidar_link'
  rate          chỉ 3 Hz
  jump          mỗi 5 s stamp nhảy tiến 3 s
Cũng công bố /tf (odom -> base_link) và /tf_static (base_link -> lidar_link) để kiểm tra TF."""
import math
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.duration import Duration
from rclpy.time import Time
from builtin_interfaces.msg import Time as TimeMsg
from geometry_msgs.msg import TransformStamped
from sensor_msgs.msg import LaserScan
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster

class Injector(Node):
    def __init__(self):
        super().__init__('fault_injector')
        self.declare_parameter('fault', 'none')
        self.fault = str(self.get_parameter('fault').value)
        hz = 3.0 if self.fault == 'rate' else 10.0
        self.pub = self.create_publisher(LaserScan, '/scan', qos_profile_sensor_data)
        self.tf = TransformBroadcaster(self); self.static = StaticTransformBroadcaster(self)
        self.static.sendTransform(self.tfmsg('base_link', 'lidar_link', (0.2, 0.0, 0.35), self.get_clock().now().to_msg()))
        self.t0 = self.get_clock().now(); self.n = 0
        self.create_timer(1.0 / hz, self.tick)
        self.get_logger().info(f'fault={self.fault}, {hz} Hz')

    def tfmsg(self, parent, child, xyz, stamp):
        m = TransformStamped(); m.header.stamp = stamp; m.header.frame_id = parent; m.child_frame_id = child
        m.transform.translation.x, m.transform.translation.y, m.transform.translation.z = map(float, xyz)
        m.transform.rotation.w = 1.0
        return m

    def shifted(self, dt):
        t = self.get_clock().now() + Duration(seconds=dt)
        return t.to_msg() if t.nanoseconds > 0 else TimeMsg()

    def tick(self):
        now = self.get_clock().now(); el = (now - self.t0).nanoseconds * 1e-9
        self.tf.sendTransform(self.tfmsg('odom', 'base_link', (0.5 * el, 0.0, 0.0), now.to_msg()))
        s = LaserScan(); s.header.frame_id = 'lidar_link'; s.header.stamp = now.to_msg()
        if self.fault == 'stamp_old': s.header.stamp = self.shifted(-0.5)
        elif self.fault == 'stamp_future': s.header.stamp = self.shifted(2.0)
        elif self.fault == 'stamp_zero': s.header.stamp = TimeMsg()
        elif self.fault == 'frame': s.header.frame_id = 'laser'
        elif self.fault == 'jump' and int(el // 5) % 2 == 1: s.header.stamp = self.shifted(3.0)
        s.angle_min, s.angle_max, s.angle_increment = -math.pi, math.pi, math.radians(1.0)
        s.range_min, s.range_max = 0.1, 12.0
        s.ranges = [4.0 + 0.5 * math.sin(math.radians(i) * 3) for i in range(360)]
        self.pub.publish(s); self.n += 1

def main():
    rclpy.init(); n = Injector()
    try: rclpy.spin(n)
    except KeyboardInterrupt: pass
    n.destroy_node(); rclpy.try_shutdown()

if __name__ == '__main__': main()

#!/usr/bin/env python3
"""LAB-00-05: nguồn dữ liệu cảm biến giả lập khi chưa có robot thật (chạy bằng ROS 2 Humble/Jazzy).

Robot đi vòng tròn (bán kính 2 m, 0.5 m/s). Công bố:
  /imu/data  sensor_msgs/Imu          200 Hz  frame imu_link   (QoS sensor data)
  /odom      nav_msgs/Odometry         50 Hz  frame odom -> base_link
  /points    sensor_msgs/PointCloud2   10 Hz  frame lidar_link (QoS sensor data), 16 vòng x 360 điểm quanh robot
  /tf        odom -> base_link;  /tf_static  base_link -> lidar_link, imu_link

  python3 sim_sensors.py --ros-args -p use_sim_time:=false
"""
import math
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from builtin_interfaces.msg import Time
from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Imu, PointCloud2
from sensor_msgs_py import point_cloud2
from std_msgs.msg import Header
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster

V, R_CIRCLE = 0.5, 2.0
W = V / R_CIRCLE

def yaw_to_quat(yaw):
    return (0.0, 0.0, math.sin(yaw / 2), math.cos(yaw / 2))     # (x, y, z, w)

class SimSensors(Node):
    def __init__(self):
        super().__init__('sim_sensors')
        self.declare_parameter('noise', 0.0)                      # độ lệch chuẩn nhiễu gia tốc/gyro; 0 = không nhiễu
        self.rng = np.random.default_rng(0)
        self.imu_pub = self.create_publisher(Imu, '/imu/data', qos_profile_sensor_data)
        self.odom_pub = self.create_publisher(Odometry, '/odom', 10)
        self.pc_pub = self.create_publisher(PointCloud2, '/points', qos_profile_sensor_data)
        self.tf_pub = TransformBroadcaster(self)
        self.static_pub = StaticTransformBroadcaster(self)
        self.publish_static()
        self.t0 = self.get_clock().now()
        self.create_timer(1 / 200, self.imu_cb)
        self.create_timer(1 / 50, self.odom_cb)
        self.create_timer(1 / 10, self.points_cb)
        self.ranges = self.make_scan()

    def now_s(self): return (self.get_clock().now() - self.t0).nanoseconds * 1e-9
    def pose(self, t):
        th = W * t
        return R_CIRCLE * math.sin(th), R_CIRCLE * (1 - math.cos(th)), th    # bắt đầu tại gốc, hướng +x

    def tf_msg(self, parent, child, xyz, quat, stamp):
        m = TransformStamped(); m.header.stamp = stamp; m.header.frame_id = parent; m.child_frame_id = child
        m.transform.translation.x, m.transform.translation.y, m.transform.translation.z = map(float, xyz)
        (m.transform.rotation.x, m.transform.rotation.y, m.transform.rotation.z, m.transform.rotation.w) = map(float, quat)
        return m

    def publish_static(self):
        st = self.get_clock().now().to_msg()
        self.static_pub.sendTransform([
            self.tf_msg('base_link', 'lidar_link', (0.2, 0.0, 0.35), (0, 0, 0, 1), st),
            self.tf_msg('base_link', 'imu_link', (0.0, 0.0, 0.12), (0, 0, 0, 1), st)])

    def make_scan(self):
        """16 vòng (góc đứng -15..+15 độ), 360 góc ngang; môi trường giả: tường hình vuông 10 m quanh robot."""
        az = np.deg2rad(np.arange(360)); pts = []
        for el in np.deg2rad(np.linspace(-15, 15, 16)):
            r = np.minimum(5.0 / np.maximum(np.abs(np.cos(az)), 1e-3), 5.0 / np.maximum(np.abs(np.sin(az)), 1e-3))
            r = np.minimum(r, 12.0) * np.cos(el)
            pts.append(np.stack([r * np.cos(az), r * np.sin(az), r * np.tan(el)], axis=1))
        return np.concatenate(pts).astype(np.float32)

    def imu_cb(self):
        s = float(self.get_parameter('noise').value)
        m = Imu(); m.header.stamp = self.get_clock().now().to_msg(); m.header.frame_id = 'imu_link'
        m.orientation_covariance[0] = -1.0                        # không có ước lượng hướng (REP-145)
        m.angular_velocity.z = W + float(self.rng.normal(0, s))
        m.linear_acceleration.x = float(self.rng.normal(0, s))
        m.linear_acceleration.y = V * W + float(self.rng.normal(0, s))   # gia tốc hướng tâm trong frame thân
        m.linear_acceleration.z = 9.81 + float(self.rng.normal(0, s))    # lực riêng: z lên đọc +g khi đứng yên
        for i in (0, 4, 8):
            m.angular_velocity_covariance[i] = max(s * s, 1e-6)
            m.linear_acceleration_covariance[i] = max(s * s, 1e-4)
        self.imu_pub.publish(m)

    def odom_cb(self):
        st = self.get_clock().now().to_msg(); x, y, th = self.pose(self.now_s()); q = yaw_to_quat(th)
        o = Odometry(); o.header.stamp = st; o.header.frame_id = 'odom'; o.child_frame_id = 'base_link'
        o.pose.pose.position.x, o.pose.pose.position.y = x, y
        (o.pose.pose.orientation.x, o.pose.pose.orientation.y, o.pose.pose.orientation.z, o.pose.pose.orientation.w) = q
        o.twist.twist.linear.x = V; o.twist.twist.angular.z = W            # twist trong frame con (base_link)
        for i, v in zip((0, 7, 35), (1e-3, 1e-3, 1e-2)): o.pose.covariance[i] = v    # x, y, yaw
        for i, v in zip((0, 7, 35), (1e-4, 1e-4, 1e-3)): o.twist.covariance[i] = v
        for i in (14, 21, 28): o.pose.covariance[i] = 1e6; o.twist.covariance[i] = 1e6   # z, roll, pitch: không quan sát
        self.odom_pub.publish(o)
        self.tf_pub.sendTransform(self.tf_msg('odom', 'base_link', (x, y, 0.0), q, st))

    def points_cb(self):
        h = Header(); h.stamp = self.get_clock().now().to_msg(); h.frame_id = 'lidar_link'
        self.pc_pub.publish(point_cloud2.create_cloud_xyz32(h, self.ranges))

def main():
    rclpy.init(); n = SimSensors()
    try: rclpy.spin(n)
    except KeyboardInterrupt: pass
    n.destroy_node(); rclpy.try_shutdown()

if __name__ == '__main__': main()

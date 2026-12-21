#!/usr/bin/env python3

"""
Waypoint Navigator for Tracked Manipulator R2
Drives left/right tracks directly (Gazebo-compatible)
"""

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from std_msgs.msg import Float64
import math


class TrackedWaypointNavigator(Node):

    def __init__(self):
        super().__init__('tracked_waypoint_navigator')

        # Track#!/usr/bin/env python3

"""
Waypoint Navigator for Tracked Manipulator R2
Publishes geometry_msgs/msg/Twist to /r2/cmd_vel and subscribes to /odom
"""

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
import math


class TrackedWaypointNavigator(Node):

    def __init__(self):
        super().__init__('tracked_waypoint_navigator')

        # Base velocity publisher (already bridged to /model/simple_tracked/cmd_vel)
        self.cmd_vel_pub = self.create_publisher(
            Twist,
            '/r2/cmd_vel',
            10
        )

        # Odometry subscriber (already bridged from /model/simple_tracked/odometry)
        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

        # Waypoints (X, Y in odom frame)
        self.waypoints = [
            ("Home", 0.55, 1.40),
            ("Rack", 2.6, 2.4),
        ]

        self.current_waypoint = 0
        self.current_pose = None

        # Control parameters
        self.forward_speed = 0.5      # m/s linear.x
        self.turn_speed = 0.5         # rad/s angular.z
        self.angle_tolerance = 0.1    # rad
        self.distance_tolerance = 0.25

        self.timer = self.create_timer(0.1, self.control_loop)

        self.get_logger().info("🧭 Tracked Waypoint Navigator Started (Twist /r2/cmd_vel)")

    # --------------------------------------------------

    def odom_callback(self, msg):
        self.current_pose = msg.pose.pose

    # --------------------------------------------------

    def get_yaw(self):
        q = self.current_pose.orientation
        return math.atan2(
            2.0 * (q.w * q.z + q.x * q.y),
            1.0 - 2.0 * (q.y * q.y + q.z * q.z)
        )

    # --------------------------------------------------

    def distance_to_goal(self, gx, gy):
        dx = gx - self.current_pose.position.x
        dy = gy - self.current_pose.position.y
        return math.sqrt(dx * dx + dy * dy)

    # --------------------------------------------------

    def angle_to_goal(self, gx, gy):
        dx = gx - self.current_pose.position.x
        dy = gy - self.current_pose.position.y
        goal_angle = math.atan2(dy, dx)

        yaw = self.get_yaw()
        error = goal_angle - yaw

        while error > math.pi:
            error -= 2 * math.pi
        while error < -math.pi:
            error += 2 * math.pi

        return error

    # --------------------------------------------------

    def control_loop(self):

        if self.current_pose is None:
            return

        if self.current_waypoint >= len(self.waypoints):
            self.stop_robot()
            self.get_logger().info("✅ All waypoints reached")
            self.timer.cancel()
            return

        name, gx, gy = self.waypoints[self.current_waypoint]

        distance = self.distance_to_goal(gx, gy)
        angle_error = self.angle_to_goal(gx, gy)

        cmd = Twist()

        # Waypoint reached
        if distance < self.distance_tolerance:
            self.stop_robot()
            self.get_logger().info(f"🎯 Reached waypoint: {name}")
            self.current_waypoint += 1
            return

        # Rotate in place
        if abs(angle_error) > self.angle_tolerance:
            cmd.linear.x = 0.0
            cmd.angular.z = self.turn_speed if angle_error > 0 else -self.turn_speed
        else:
            # Drive forward
            cmd.linear.x = self.forward_speed
            cmd.angular.z = 0.0

        self.cmd_vel_pub.publish(cmd)

        self.get_logger().info(
            f"{name} | Dist: {distance:.2f} m | "
            f"Angle: {math.degrees(angle_error):.1f}° | "
            f"Pos: ({self.current_pose.position.x:.2f}, "
            f"{self.current_pose.position.y:.2f})"
        )

    # --------------------------------------------------

    def stop_robot(self):
        stop = Twist()
        stop.linear.x = 0.0
        stop.angular.z = 0.0
        self.cmd_vel_pub.publish(stop)


# ======================================================

def main(args=None):
    rclpy.init(args=args)
    node = TrackedWaypointNavigator()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.stop_robot()
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
        
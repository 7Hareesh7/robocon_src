#!/usr/bin/env python3

"""
R2 Robot - Autonomous Spear Assembly Task
Task Flow:
1. Navigate to spear head rack
2. Detect spear head position
3. Pick up spear head with vacuum gripper
4. Navigate to staff assembly rack
5. Place spear head on staff
6. Repeat
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, PoseStamped
from sensor_msgs.msg import Image, CameraInfo
from std_msgs.msg import Float64, Bool
from nav_msgs.msg import Odometry
import math
import time
import cv2
from cv_bridge import CvBridge
import numpy as np

class SpearAssemblyTask(Node):
    def __init__(self):
        super().__init__('spear_assembly_task')
        
        # Publishers
        self.cmd_vel_pub = self.create_publisher(Twist, '/r2/cmd_vel', 10)
        self.shoulder_pan_pub = self.create_publisher(Float64, '/model/tracked_manipulator_r2/shoulder_pan_cmd', 10)
        self.shoulder_lift_pub = self.create_publisher(Float64, '/model/tracked_manipulator_r2/shoulder_lift_cmd', 10)
        self.elbow_pub = self.create_publisher(Float64, '/model/tracked_manipulator_r2/elbow_cmd', 10)
        self.wrist_pub = self.create_publisher(Float64, '/model/tracked_manipulator_r2/wrist_cmd', 10)
        self.vacuum_pub = self.create_publisher(Bool, '/r2/vacuum_gripper/enable', 10)
        
        # Subscribers
        self.odom_sub = self.create_subscription(Odometry, '/r2/odometry', self.odom_callback, 10)
        self.camera_sub = self.create_subscription(Image, '/r1/rgbd_camera/image', self.camera_callback, 10)
        
        # State variables
        self.current_pose = None
        self.current_image = None
        self.bridge = CvBridge()
        
        # Task state machine
        self.state = 'INIT'
        self.spears_collected = 0
        self.max_spears = 3
        
        # Waypoints (x, y, yaw) - Measured from your arena
        self.WAYPOINT_HOME = (0.55, 1.4, 3.14159)  # Starting position
        self.WAYPOINT_SPEAR_RACK = (5.5, -3.0, 0.0)  # Spear head rack position
        self.WAYPOINT_STAFF_RACK = (1.5, 4.0, 1.57)  # Staff assembly rack position
        
        # Spear head positions (relative to rack) - 9 spear heads in 3x3 grid
        self.spear_positions = [
            # Row 1 (height ~0.84m)
            {'x': 5.173, 'y': -1.8, 'z': 0.835, 'name': 'spear_1'},
            {'x': 6.373, 'y': -1.8, 'z': 0.62, 'name': 'spear_4'},
            {'x': 7.573, 'y': -1.8, 'z': 0.44, 'name': 'spear_7'},
            # Row 2 (height ~0.62-0.95m)
            {'x': 5.173, 'y': -3.0, 'z': 0.62, 'name': 'spear_2'},
            {'x': 6.373, 'y': -3.0, 'z': 0.95, 'name': 'spear_5'},
            {'x': 7.573, 'y': -3.0, 'z': 0.62, 'name': 'spear_8'},
            # Row 3 (height ~0.44-0.62m)
            {'x': 5.173, 'y': -4.2, 'z': 0.44, 'name': 'spear_3'},
            {'x': 6.373, 'y': -4.2, 'z': 0.62, 'name': 'spear_6'},
            {'x': 7.573, 'y': -4.2, 'z': 0.44, 'name': 'spear_9'},
        ]
        
        self.current_spear_index = 0
        
        # Control parameters
        self.linear_speed = 0.3
        self.angular_speed = 0.5
        self.distance_tolerance = 0.15
        self.angle_tolerance = 0.1
        
        # Timer for main control loop
        self.timer = self.create_timer(0.1, self.control_loop)
        
        self.get_logger().info('🤖 Spear Assembly Task Started!')
        self.get_logger().info(f'Target: Collect {self.max_spears} spears')
    
    def odom_callback(self, msg):
        """Update current pose from odometry"""
        self.current_pose = msg.pose.pose
    
    def camera_callback(self, msg):
        """Process camera image for spear detection"""
        try:
            self.current_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        except Exception as e:
            self.get_logger().error(f'Camera error: {e}')
    
    def detect_red_spear(self):
        """Detect red spear head in camera view using color detection"""
        if self.current_image is None:
            return None
        
        # Convert to HSV for better color detection
        hsv = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2HSV)
        
        # Red color range (spear heads are red)
        lower_red1 = np.array([0, 100, 100])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([160, 100, 100])
        upper_red2 = np.array([180, 255, 255])
        
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = cv2.bitwise_or(mask1, mask2)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            # Find largest red object
            largest_contour = max(contours, key=cv2.contourArea)
            
            if cv2.contourArea(largest_contour) > 500:  # Minimum area threshold
                M = cv2.moments(largest_contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    
                    self.get_logger().info(f'🔴 Spear detected at pixel ({cx}, {cy})')
                    return (cx, cy)
        
        return None
    
    def get_distance_to_goal(self, goal_x, goal_y):
        """Calculate distance to target waypoint"""
        if self.current_pose is None:
            return float('inf')
        
        dx = goal_x - self.current_pose.position.x
        dy = goal_y - self.current_pose.position.y
        return math.sqrt(dx**2 + dy**2)
    
    def get_angle_to_goal(self, goal_x, goal_y):
        """Calculate angle to target waypoint"""
        if self.current_pose is None:
            return 0.0
        
        dx = goal_x - self.current_pose.position.x
        dy = goal_y - self.current_pose.position.y
        goal_angle = math.atan2(dy, dx)
        
        # Get current yaw from quaternion
        q = self.current_pose.orientation
        current_yaw = math.atan2(2.0*(q.w*q.z + q.x*q.y), 1.0 - 2.0*(q.y**2 + q.z**2))
        
        angle_diff = goal_angle - current_yaw
        
        # Normalize to [-pi, pi]
        while angle_diff > math.pi:
            angle_diff -= 2*math.pi
        while angle_diff < -math.pi:
            angle_diff += 2*math.pi
        
        return angle_diff
    
    def navigate_to_waypoint(self, x, y):
        """Navigate to a specific waypoint"""
        distance = self.get_distance_to_goal(x, y)
        
        if distance < self.distance_tolerance:
            self.stop_robot()
            return True  # Reached waypoint
        
        angle_to_goal = self.get_angle_to_goal(x, y)
        
        cmd = Twist()
        
        # Rotate to face goal first
        if abs(angle_to_goal) > self.angle_tolerance:
            cmd.linear.x = 0.0
            cmd.angular.z = self.angular_speed if angle_to_goal > 0 else -self.angular_speed
        else:
            # Move forward
            cmd.linear.x = min(self.linear_speed, distance * 0.5)  # Slow down near goal
            cmd.angular.z = 0.0
        
        self.cmd_vel_pub.publish(cmd)
        return False  # Still navigating
    
    def stop_robot(self):
        """Stop all robot motion"""
        cmd = Twist()
        self.cmd_vel_pub.publish(cmd)
    
    def move_arm_to_position(self, shoulder_pan, shoulder_lift, elbow, wrist):
        """Move arm to specific joint positions"""
        msg_pan = Float64()
        msg_pan.data = shoulder_pan
        self.shoulder_pan_pub.publish(msg_pan)
        
        msg_lift = Float64()
        msg_lift.data = shoulder_lift
        self.shoulder_lift_pub.publish(msg_lift)
        
        msg_elbow = Float64()
        msg_elbow.data = elbow
        self.elbow_pub.publish(msg_elbow)
        
        msg_wrist = Float64()
        msg_wrist.data = wrist
        self.wrist_pub.publish(msg_wrist)
    
    def arm_home_position(self):
        """Move arm to home/stowed position"""
        self.move_arm_to_position(0.0, 0.0, 0.0, 0.0)
        self.get_logger().info('🏠 Arm moving to home position')
    
    def arm_reach_spear(self, spear_pos):
        """
        Calculate and move arm to reach spear at given position
        Spear position: {'x': X, 'y': Y, 'z': Z}
        """
        # Simple inverse kinematics for reaching
        # Adjust these based on your robot's arm configuration
        
        z_height = spear_pos['z']
        
        # Convert height to joint angles (simplified)
        if z_height > 0.8:  # High spears
            shoulder_lift = -0.5
            elbow = 1.0
        elif z_height > 0.6:  # Medium spears
            shoulder_lift = -0.3
            elbow = 0.7
        else:  # Low spears
            shoulder_lift = 0.0
            elbow = 0.5
        
        self.move_arm_to_position(
            shoulder_pan=0.0,
            shoulder_lift=shoulder_lift,
            elbow=elbow,
            wrist=-0.5
        )
        
        self.get_logger().info(f'🦾 Arm reaching for spear at height {z_height:.2f}m')
    
    def vacuum_on(self):
        """Turn ON vacuum gripper"""
        msg = Bool()
        msg.data = True
        self.vacuum_pub.publish(msg)
        self.get_logger().info('🟢 VACUUM ON')
    
    def vacuum_off(self):
        """Turn OFF vacuum gripper"""
        msg = Bool()
        msg.data = False
        self.vacuum_pub.publish(msg)
        self.get_logger().info('🔴 VACUUM OFF')
    
    def control_loop(self):
        """Main state machine control loop"""
        
        if self.state == 'INIT':
            self.get_logger().info('📍 State: INITIALIZATION')
            self.arm_home_position()
            time.sleep(1)
            self.state = 'NAVIGATE_TO_SPEAR_RACK'
        
        elif self.state == 'NAVIGATE_TO_SPEAR_RACK':
            self.get_logger().info('📍 State: NAVIGATING TO SPEAR RACK')
            x, y, yaw = self.WAYPOINT_SPEAR_RACK
            
            if self.navigate_to_waypoint(x, y):
                self.get_logger().info('✅ Reached spear rack!')
                self.state = 'DETECT_SPEAR'
        
        elif self.state == 'DETECT_SPEAR':
            self.get_logger().info('📍 State: DETECTING SPEAR')
            
            # Get next spear position
            if self.current_spear_index < len(self.spear_positions):
                spear_pos = self.spear_positions[self.current_spear_index]
                self.get_logger().info(f'🎯 Target: {spear_pos["name"]} at ({spear_pos["x"]:.2f}, {spear_pos["y"]:.2f}, {spear_pos["z"]:.2f})')
                self.current_target_spear = spear_pos
                self.state = 'POSITION_ARM'
            else:
                self.get_logger().info('✅ All spears collected!')
                self.state = 'COMPLETE'
        
        elif self.state == 'POSITION_ARM':
            self.get_logger().info('📍 State: POSITIONING ARM')
            self.arm_reach_spear(self.current_target_spear)
            time.sleep(2)  # Wait for arm to move
            self.state = 'PICK_SPEAR'
        
        elif self.state == 'PICK_SPEAR':
            self.get_logger().info('📍 State: PICKING SPEAR')
            self.vacuum_on()
            time.sleep(1.5)  # Wait for vacuum to grip
            self.get_logger().info(f'✅ Picked spear {self.current_spear_index + 1}')
            self.state = 'RETRACT_ARM'
        
        elif self.state == 'RETRACT_ARM':
            self.get_logger().info('📍 State: RETRACTING ARM')
            self.arm_home_position()
            time.sleep(2)
            self.current_spear_index += 1
            self.spears_collected += 1
            
            if self.spears_collected >= self.max_spears:
                self.state = 'NAVIGATE_TO_STAFF_RACK'
            else:
                self.state = 'DETECT_SPEAR'
        
        elif self.state == 'NAVIGATE_TO_STAFF_RACK':
            self.get_logger().info('📍 State: NAVIGATING TO STAFF RACK')
            x, y, yaw = self.WAYPOINT_STAFF_RACK
            
            if self.navigate_to_waypoint(x, y):
                self.get_logger().info('✅ Reached staff rack!')
                self.state = 'PLACE_SPEAR'
        
        elif self.state == 'PLACE_SPEAR':
            self.get_logger().info('📍 State: PLACING SPEAR ON STAFF')
            # Extend arm over staff rack
            self.move_arm_to_position(0.0, -0.3, 0.5, 0.0)
            time.sleep(2)
            
            # Release spear
            self.vacuum_off()
            time.sleep(1)
            
            self.get_logger().info('✅ Spear placed on staff!')
            self.state = 'COMPLETE'
        
        elif self.state == 'COMPLETE':
            self.get_logger().info('🎉 TASK COMPLETE!')
            self.get_logger().info(f'📊 Spears collected: {self.spears_collected}/{self.max_spears}')
            self.stop_robot()
            self.arm_home_position()
            self.timer.cancel()

def main(args=None):
    rclpy.init(args=args)
    task_node = SpearAssemblyTask()
    
    try:
        rclpy.spin(task_node)
    except KeyboardInterrupt:
        pass
    
    task_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

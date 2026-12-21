#!/usr/bin/env python3

"""
Simple Vacuum Gripper Controller for R2 Robot
Uses DetachableJoint to attach/detach objects

USAGE:
    python3 vacuum_control.py attach   # Attach nearby objects
    python3 vacuum_control.py detach   # Release objects
"""

import rclpy
from rclpy.node import Node
from gz.msgs import EntityFactory_V_pb2, Boolean_pb2
from std_msgs.msg import Bool
import sys

class VacuumGripperControl(Node):
    def __init__(self):
        super().__init__('vacuum_gripper_control')
        
        # Publisher for detachable joint enable/disable
        self.detach_pub = self.create_publisher(
            Bool,
            '/model/tracked_manipulator_r2/vacuum/enable',
            10
        )
        
        self.get_logger().info('Vacuum Gripper Control Node Started')
    
    def attach_object(self):
        """Enable vacuum - attach nearby objects"""
        msg = Bool()
        msg.data = True
        self.detach_pub.publish(msg)
        self.get_logger().info('🟢 VACUUM ON - Attaching objects')
    
    def detach_object(self):
        """Disable vacuum - release objects"""
        msg = Bool()
        msg.data = False
        self.detach_pub.publish(msg)
        self.get_logger().info('🔴 VACUUM OFF - Releasing objects')

def main(args=None):
    if len(sys.argv) < 2:
        print("Usage: python3 vacuum_control.py [attach|detach]")
        return
    
    command = sys.argv[1].lower()
    
    rclpy.init(args=args)
    controller = VacuumGripperControl()
    
    if command == 'attach':
        controller.attach_object()
    elif command == 'detach':
        controller.detach_object()
    else:
        print("Invalid command. Use 'attach' or 'detach'")
    
    # Give time for message to publish
    rclpy.spin_once(controller, timeout_sec=0.5)
    controller.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from geometry_msgs.msg import PoseStamped
from rclpy.duration import Duration

def main():
    rclpy.init()
    navigator = BasicNavigator()

    # 1. Wait for Navigation Stack to be fully ready
    navigator.waitUntilNav2Active()

    # 2. Define the Goal Pose (The Spear Rack Location)
    # Replace these X and Y values with the ones you find in RViz
    goal_pose = PoseStamped()
    goal_pose.header.frame_id = 'map'
    goal_pose.header.stamp = navigator.get_clock().now().to_msg()
    goal_pose.pose.position.x = 2.5  # <--- CHANGE THIS
    goal_pose.pose.position.y = -1.2 # <--- CHANGE THIS
    goal_pose.pose.orientation.w = 1.0 # Facing forward

    # 3. Send the Goal
    print("Moving R2 to the Spear Rack...")
    navigator.goToPose(goal_pose)

    # 4. Monitor Progress
    i = 0
    while not navigator.isTaskComplete():
        i += 1
        feedback = navigator.getFeedback()
        if feedback and i % 5 == 0:
            print(f'Estimated time of arrival: {Duration.from_msg(feedback.estimated_time_remaining).nanoseconds / 1e9:.1f} seconds')

    # 5. Check Result
    result = navigator.getResult()
    if result == TaskResult.SUCCEEDED:
        print('R2 has reached the Spear Rack!')
    elif result == TaskResult.CANCELED:
        print('Mission was canceled!')
    elif result == TaskResult.FAILED:
        print('Mission failed!')

    rclpy.shutdown()

if __name__ == '__main__':
    main()

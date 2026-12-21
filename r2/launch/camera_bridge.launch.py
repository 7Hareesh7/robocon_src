#!/usr/bin/env python3

import os
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    """
    Simple launch file to bridge Gazebo RGBD camera to ROS2
    
    Usage:
        ros2 launch <package_name> camera_bridge.launch.py
    """
    
    return LaunchDescription([
        # Bridge for RGBD Camera Topics
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            name='rgbd_camera_bridge',
            arguments=[
                # RGB Image from Gazebo to ROS2
                '/rgbd_camera/image@sensor_msgs/msg/Image@gz.msgs.Image',
                
                # Depth Image from Gazebo to ROS2
                '/rgbd_camera/depth_image@sensor_msgs/msg/Image@gz.msgs.Image',
                
                # Camera Info from Gazebo to ROS2
                '/rgbd_camera/camera_info@sensor_msgs/msg/CameraInfo@gz.msgs.CameraInfo',
            ],
            output='screen',
            parameters=[{
                'use_sim_time': True
            }]
        ),
    ])

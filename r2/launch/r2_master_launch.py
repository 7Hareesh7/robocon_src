#!/usr/bin/env python3

"""
R2 Robot Launch File - GUI ONLY VERSION
Uses bridge_config.yaml for all ROS-Gazebo communication
KEYBOARD CONTROL REMOVED - Only GUI for arm and flipper control
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    # Get the package directory
    pkg_r2 = get_package_share_directory('r2')
    
    # Paths to files
    world_file = os.path.join(pkg_r2, 'world', 'model.sdf')
    bridge_config = os.path.join(pkg_r2, 'config', 'bridge_config.yaml')
    
    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    use_gui_control = LaunchConfiguration('use_gui_control', default='true')
    
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time', default_value='true', description='Use simulation time'
    )
    declare_use_gui_control = DeclareLaunchArgument(
        'use_gui_control', default_value='true', description='Launch R2 GUI control'
    )

    # 1. Launch Gazebo Sim
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
        ]),
        launch_arguments={'gz_args': f'-r {world_file}'}.items(),
    )

    # 2. Unified ROS-Gazebo Bridge using bridge_config.yaml
    ros_gz_bridge = TimerAction(
        period=3.0,  # Wait for Gazebo to start
        actions=[
            Node(
                package='ros_gz_bridge',
                executable='parameter_bridge',
                name='ros_gz_bridge',
                parameters=[{
                    'config_file': bridge_config,
                    'use_sim_time': use_sim_time
                }],
                output='screen'
            )
        ]
    )

    # 3. Dedicated Bridge for /clock, /odometry, and /tf (unique node name)
    gz_tf_bridge = TimerAction(
        period=3.0,
        actions=[
            Node(
                package='ros_gz_bridge',
                executable='parameter_bridge',
                name='gz_tf_bridge',
                output='screen',
                arguments=[
                    '/odometry@nav_msgs/msg/Odometry[gz.msgs.Odometry',
                    '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
                ],
            )
        ]
    )

    # 4. GUI Control Panel (robot_r2.py) - ONLY CONTROL INTERFACE
    gui_control = TimerAction(
        period=5.0,  # Wait for everything to initialize
        actions=[
            Node(
                condition=IfCondition(use_gui_control),
                package='r2',
                executable='robot_r2.py',
                name='r2_gui_control',
                output='screen',
                parameters=[{'use_sim_time': use_sim_time}]
            )
        ]
    )

    return LaunchDescription([
        declare_use_sim_time,
        declare_use_gui_control,
        gz_sim,
        ros_gz_bridge,
        #gz_tf_bridge,
        gui_control,
    ])

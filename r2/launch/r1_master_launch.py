import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node

def generate_launch_description():
    # Absolute paths
    world_path = "/home/hareesh/robocon/src/r2/world/model.sdf"
    bridge_config = "/home/hareesh/robocon/src/r2/config/bridge_config.yaml"
    arm_gui_script = "/home/hareesh/robocon/src/r2/launch/robot_r1(ur3_control).py"
    base_keyboard_script = "/home/hareesh/robocon/src/r2/launch/robot_r1(base_control).py"

    return LaunchDescription([
        # 1. Start Gazebo Sim
        ExecuteProcess(
            cmd=['gz', 'sim', '-r', world_path],
            output='screen'
        ),

        # 2. Start the ROS-Gazebo Bridge
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            parameters=[{'config_file': bridge_config}],
            output='screen'
        ),

        # 3. Start Base Movement Keyboard Control in xterm
        ExecuteProcess(
            cmd=['xterm', '-hold', '-T', 'R1 Base Keyboard Control', 
                 '-geometry', '80x20+50+50',
                 '-fa', 'Monospace', '-fs', '11',
                 '-e', 'python3', base_keyboard_script],
            output='screen'
        ),

        # 4. Start Arm Control GUI
        ExecuteProcess(
            cmd=['python3', arm_gui_script],
            output='screen',
            additional_env={'DISPLAY': ':0'}
        )
    ])

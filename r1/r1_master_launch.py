import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node


def generate_launch_description():
    # Paths relative to this repository (r1/ and r2/ folders side by side)
    here = os.path.dirname(os.path.abspath(__file__))
    repo = os.path.dirname(here)
    world_path = os.path.join(repo, 'r2', 'world', 'model.sdf')
    bridge_config = os.path.join(repo, 'r2', 'config', 'bridge_config.yaml')
    arm_gui_script = os.path.join(here, 'robot_r1_ur3_control.py')
    base_keyboard_script = os.path.join(here, 'robot_r1_base_control.py')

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

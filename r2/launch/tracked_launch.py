from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    pkg_share = get_package_share_directory('r2')
    sdf_file_path = os.path.join(pkg_share, 'world', 'model1.sdf')
    
    # Path to an optional RViz config file if you have one saved
    # rviz_config_path = os.path.join(pkg_share, 'config', 'view_robot.rviz')

    # --- Gazebo Sim (auto play) ---
    gazebo = ExecuteProcess(
        cmd=['gz', 'sim', '-r', sdf_file_path],
        output='screen'
    )

    # --- Bridge: cmd_vel (ROS -> Gazebo) ---
    cmd_vel_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/model/vehicle_blue/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist'],
        output='screen'
    )

    # --- Bridge: odometry (Gazebo -> ROS) ---
    odom_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/model/vehicle_blue/odom@nav_msgs/msg/Odometry@gz.msgs.Odometry'],
        output='screen'
    )

    # --- RViz2 Node ---
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        # arguments=['-d', rviz_config_path], # Uncomment if you have a config file
        output='screen'
    )

    # --- Static TF Bridge (Ensures RViz can "see" the robot in the world) ---
    # This maps the Gazebo 'world' to your robot's 'base_link'
    tf_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/model/vehicle_blue/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V'],
        output='screen'
    )

    # --- Keyboard Teleop ---
    teleop = Node(
        package='teleop_twist_keyboard',
        executable='teleop_twist_keyboard',
        prefix='xterm -e',
        arguments=['-r', 'cmd_vel:=/model/vehicle_blue/cmd_vel'],
        output='screen'
    )

    return LaunchDescription([
        gazebo,
        cmd_vel_bridge,
        odom_bridge,
        tf_bridge,
        rviz,
        teleop
    ])

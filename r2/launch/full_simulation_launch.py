import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    
    # Path to your SDF world file
    world_file = '/home/hareesh/robocon/src/r2/world/model.sdf'  # Adjust path as needed
    
    # Launch Gazebo with your world
    gazebo = ExecuteProcess(
        cmd=['gz', 'sim', '-r', world_file],
        output='screen'
    )
    
    # ROS-Gazebo Bridge for RGBD Camera
    camera_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='rgbd_camera_bridge',
        arguments=[
            # RGB Image
            '/rgbd_camera/image@sensor_msgs/msg/Image@gz.msgs.Image',
            # Depth Image  
            '/rgbd_camera/depth_image@sensor_msgs/msg/Image@gz.msgs.Image',
            # Camera Info
            '/rgbd_camera/camera_info@sensor_msgs/msg/CameraInfo@gz.msgs.CameraInfo',
        ],
        remappings=[
            ('/rgbd_camera/image', '/rgbd_camera/image'),
            ('/rgbd_camera/depth_image', '/rgbd_camera/depth_image'),
            ('/rgbd_camera/camera_info', '/rgbd_camera/camera_info'),
        ],
        output='screen'
    )
    
    # Additional bridge for robot control (if needed)
    robot_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='robot_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry@gz.msgs.Odometry',
            '/joint_states@sensor_msgs/msg/JointState@gz.msgs.Model',
        ],
        output='screen'
    )
    
    # Spear Head Detector Node
    spear_detector = Node(
        package='r2',  # Replace with your actual package name
        executable='spear_head_detector_with_depth.py',
        name='spear_head_detector',
        output='screen',
        parameters=[{
            'use_sim_time': True
        }]
    )
    
    return LaunchDescription([
        gazebo,
        camera_bridge,
        robot_bridge,
        spear_detector,
    ])

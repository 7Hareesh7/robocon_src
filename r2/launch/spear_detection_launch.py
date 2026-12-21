import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    
    # ROS-Gazebo Bridge for RGBD Camera
    # This bridges the camera topics from Gazebo to ROS2
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            # RGB Image
            '/rgbd_camera/image@sensor_msgs/msg/Image@gz.msgs.Image',
            # Depth Image
            '/rgbd_camera/depth_image@sensor_msgs/msg/Image@gz.msgs.Image',
            # Camera Info
            '/rgbd_camera/camera_info@sensor_msgs/msg/CameraInfo@gz.msgs.CameraInfo',
            # Points cloud (optional)
            '/rgbd_camera/points@sensor_msgs/msg/PointCloud2@gz.msgs.PointCloudPacked',
        ],
        output='screen'
    )
    
    # Spear Head Detector Node
    spear_detector = Node(
        package='r2',  # Replace with your package name
        executable='spear_head_detector.py',
        name='spear_head_detector',
        output='screen',
        parameters=[{
            'use_sim_time': True
        }]
    )
    
    # Image View (Optional - to visualize the detection)
    image_view = Node(
        package='rqt_image_view',
        executable='rqt_image_view',
        name='image_view',
        arguments=['/spear_head_detection/output'],
        output='screen'
    )
    
    return LaunchDescription([
        bridge,
        spear_detector,
        # image_view,  # Uncomment if you want to auto-launch image viewer
    ])

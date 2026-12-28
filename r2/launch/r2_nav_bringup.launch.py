from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os
from launch.actions import IncludeLaunchDescription, TimerAction, ExecuteProcess

def generate_launch_description():
    rtabmap_launch = os.path.join(
        get_package_share_directory('rtabmap_launch'), 'launch', 'rtabmap.launch.py'
    )
    nav2_launch = os.path.join(
        get_package_share_directory('nav2_bringup'), 'launch', 'navigation_launch.py'
    )
    rviz_launch = os.path.join(
        get_package_share_directory('nav2_bringup'), 'launch', 'rviz_launch.py'
    )

    # Relays
    tf_relay = Node(
        package='topic_tools',
        executable='relay',
        name='tf_relay',
        arguments=['/r2/tf', '/tf'],
        output='screen'
    )
    cmd_vel_relay = Node(
        package='topic_tools',
        executable='relay',
        name='cmd_vel_relay',
        arguments=['/cmd_vel', '/r2/cmd_vel'],
        output='screen'
    )
    map_relay = Node(
        package='topic_tools',
        executable='relay',
        name='map_relay',
        arguments=['/rtabmap/map', '/map'],
        output='screen'
    )

    # Static transforms (temporary until Gazebo bridge publishes them directly)
    map_to_odom = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='map_to_odom_tf',
        arguments=['0', '0', '0', '0', '0', '0', 'map', 'tracked_manipulator_r2/odom']
    )

    odom_to_base = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='odom_to_base_tf',
        arguments=['0', '0', '0', '0', '0', '0', 'tracked_manipulator_r2/odom', 'base_link']
    )
    base_to_cam = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='base_to_cam_tf',
        arguments=['0.2', '0', '0.3', '0', '0', '0', 'base_link', 'tracked_manipulator_r2/rgbd_camera_link/rgbd_camera']
    )

    

    # RTAB-Map (Localization mode)
    rtabmap = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(rtabmap_launch),
        launch_arguments={
            'localization': 'true',
            'use_sim_time': 'true',
            'visual_odometry': 'false',
            'rgb_topic': '/camera/image_raw',
            'depth_topic': '/camera/depth_image',
            'camera_info_topic': '/camera/camera_info',
            'odom_topic': '/odom',
            'odom_frame_id': 'tracked_manipulator_r2/odom',
            'frame_id': 'base_link',
            'approx_sync': 'true',
            'approx_sync_max_interval': '0.05',
            'Reg/Force3DoF': 'true',
        }.items()
    )

    # Nav2 (delayed slightly so TF and /map are ready first)
    # Nav2 (delayed slightly so TF and /map are ready first)
    nav2 = TimerAction(
        period=5.0,
        actions=[
            ExecuteProcess(
                cmd=[
                    'ros2', 'launch', 'nav2_bringup', 'navigation_launch.py',
                    'use_sim_time:=true',
                    'autostart:=true',
                    'params_file:=/home/hareesh/robocon/nav2_r2_params.yaml',
                ],
                output='screen',
            )
        ]
    )

    # RViz2
    rviz = TimerAction(
        period=7.0,
        actions=[
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(rviz_launch),
                launch_arguments={'use_sim_time': 'true'}.items()
            )
        ]
    )

    return LaunchDescription([
        #tf_relay,
        cmd_vel_relay,
        map_relay,
        map_to_odom,
        odom_to_base,
        base_to_cam,
        rtabmap,
        nav2,
        rviz,
    ])

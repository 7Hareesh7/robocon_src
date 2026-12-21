from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    pkg_share = get_package_share_directory('r2')
    rviz_config_file = os.path.join(pkg_share, 'config', 'r2.rviz')
    ekf_config_path = os.path.join(pkg_share, 'config', 'ekf.yaml')

    # 1. EKF Node - Fuses IMU + Wheel Odometry
    robot_localization_node = Node(
       package='robot_localization',
       executable='ekf_node',
       name='ekf_filter_node',
       output='screen',
       parameters=[ekf_config_path, {'use_sim_time': True}]
    )

    camera_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        arguments=['0.1', '0', '0.4', '0', '0', '0', 'base_link', 'simple_tracked/rgbd_camera_link/rgbd_camera']
    )

    world_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        arguments=['0', '0', '0', '0', '0', '0', 'world', 'odom_ground_truth']
    )   


    # 3. RTAB-Map Node (3D SLAM)

    rtabmap_node = Node(
        package='rtabmap_slam', executable='rtabmap', output='screen',
        parameters=[{
            'use_sim_time': True,
            'subscribe_depth': True,
            'subscribe_rgb': True,
            'frame_id': 'base_link',           # Robot local frame
            'map_frame_id': 'map',             # Global map frame
            'odom_frame_id': 'world',          # Matches your ground truth frame
            'approx_sync': True,               # Handles small time offsets between sensors
            'queue_size': 30,                  # Buffer for high-latency data
            
            # --- 3D Grid Settings for 5cm Blocks ---
            'Grid/3D': 'true',                 # Full 3D occupancy grid
            'Grid/FromDepth': 'true',          # Build map from depth camera data
            'Grid/RayTracing': 'true',         # Clears ghost obstacles
            'Grid/MinDepth': '0.01',            # Ignore very close noise
            'Grid/MaxDepth': '4.0',            # Reliable range for obstacle detection
            'Grid/MaxGroundHeight': '0.04',    # Crucial: Must be < 0.05 to see arena blocks
            'Grid/MaxObstacleHeight': '1.5',   # Ignore ceiling/high structures
            'Grid/CellSize': '0.02',           # High resolution for small block detection
            
            # --- IMU and Sync Fixes ---
            'wait_for_transform': 0.5,         # Time to wait for TF to be available
            'optimizer_iterations': 30,        # Quality of map optimization
            'RGBD/NeighborLinkRefining': 'true', # Smooths out drift during collisions
            'Mem/IncrementalMemory': 'true',   # Continue building the map (SLAM mode)
            'Mem/InitWMWithAllNodes': 'true'
        }],
        remappings=[
            ('odom', '/odom_ground_truth'),     # Your working odom source
            ('rgb/image', '/rgbd_camera/image'),
            ('depth/image', '/rgbd_camera/depth_image'),
            ('rgb/camera_info', '/rgbd_camera/camera_info'),
            ('imu', '/imu'),
        ]
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_config_file],
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    return LaunchDescription([
        robot_localization_node,
        camera_tf,
        rtabmap_node,
        rviz,
        world_tf
       
    ])
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        # 1. Static TF: odom -> tracked_manipulator_r2/odom
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='odom_static_tf',
            parameters=[{'use_sim_time': True}],
            arguments=[
                '--x', '0.0', '--y', '0.0', '--z', '0.0',
                '--roll', '0.0', '--pitch', '0.0', '--yaw', '0.0',
                '--frame-id', 'odom',
                '--child-frame-id', 'tracked_manipulator_r2/odom'
            ]
        ),

        # 2. Visual Odometry (publishes odom -> base_link TF from camera)
        Node(
            package='rtabmap_odom',
            executable='rgbd_odometry',
            name='rgbd_odometry',
            output='screen',
            parameters=[{
                'use_sim_time': True,
                'frame_id': 'base_link',
                'odom_frame_id': 'odom',
                'publish_tf': True,
                'approx_sync': True,
                'wait_imu_to_init': False,
            }],
            remappings=[
                ('rgb/image', '/camera/image_raw'),
                ('depth/image', '/camera/depth_image'),
                ('rgb/camera_info', '/camera/camera_info'),
                ('odom', '/odom'),
            ]
        ),

        # 3. Static TF: base_link -> rgbd_camera
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='camera_static_tf',
            parameters=[{'use_sim_time': True}],
            arguments=[
                '--x', '0.0', '--y', '0.0', '--z', '0.2',
                '--roll', '-1.5708', '--pitch', '0.0', '--yaw', '-1.5708',
                '--frame-id', 'base_link',
                '--child-frame-id', 'tracked_manipulator_r2/rgbd_camera_link/rgbd_camera'
            ]
        ),

        # 4. RTAB-Map SLAM
        Node(
            package='rtabmap_slam',
            executable='rtabmap',
            output='screen',
            parameters=[{
                'frame_id': 'base_link',
                'odom_frame_id': 'odom',
                'subscribe_depth': True,
                'Grid/3D': 'true',
                'Grid/FromDepth': 'true',
                'Grid/RangeMin': '0.1',
                'Grid/RangeMax': '5.0',
                'Grid/MaxObstacleHeight': '2.0',
                'Cloud/VoxelSize': '0.05',
                'Cloud/MaxDepth': '5.0',
                'subscribe_rgb': True,
                'approx_sync': True,
                'use_sim_time': True,
                # Optimize for Jetson
                'RGBD/OptimizeMaxError': '3.0',
                'Vis/MinInliers': '10',
                'Mem/IncrementalMemory': 'true',
            }],
            remappings=[
                ('rgb/image', '/camera/image_raw'),
                ('depth/image', '/camera/depth_image'),
                ('rgb/camera_info', '/camera/camera_info'),
                ('odom', '/odom'),
            ]
        ),
    ])
# Robocon Source Code

My work on the two Robocon robots, built with **ROS 2 Humble**.

| Robot | My role | Folder |
|-------|---------|--------|
| R1 | Weapon assembly control: keyboard base control and a GUI panel for the lift and arm | [`r1/`](r1) |
| R2 | Master launch, visual SLAM and waypoint navigation | [`r2/`](r2) |

## R2: tracked manipulator (simulated in Gazebo)

R2 is a tracked manipulator robot simulated in Gazebo. My part covers three things, running together in the weapon assembly arena.

Demo video: https://youtu.be/K_ZkMKiKNI4

[![Robocon R2 visual SLAM demo](https://img.youtube.com/vi/K_ZkMKiKNI4/hqdefault.jpg)](https://youtu.be/K_ZkMKiKNI4)

### 1. Master launch (`r2_master_launch.py`)

One launch file starts everything:
- the Gazebo world (`world/model.sdf`) through `ros_gz_sim`
- the ROS-Gazebo bridge (`ros_gz_bridge`), configured in `config/bridge_config.yaml`
- the GUI control panel for the arm and flipper (`robot_r2.py`), switched with `use_gui_control`

### 2. Visual SLAM (`visual_slam.py`)

- **RTAB-Map** (`rtabmap_slam`) builds a 3D map from the RGB-D camera
- **RGB-D visual odometry** (`rtabmap_odom/rgbd_odometry`) publishes the `odom` to `base_link` transform
- Static transforms connect the `odom` frame to the simulator's odom frame and `base_link` to the camera frame
- Camera topics: `/camera/image_raw`, `/camera/depth_image`, `/camera/camera_info`
- Runs on simulation time (`use_sim_time`)

### 3. Waypoint navigation (`tracked_waypoint_navigator.py`)

A ROS 2 node that drives the tracked base through waypoints in the arena:
- reads the robot pose from `/odom`
- rotates in place until it faces the goal (angle tolerance 0.1 rad), then drives forward (0.5 m/s)
- stops when within 0.25 m of the waypoint and moves to the next one
- publishes `geometry_msgs/Twist` on `/r2/cmd_vel`
- waypoints: **Home** (0.55, 1.40) then **Rack** (2.6, 2.4)

## Build and run

Put the `r2` folder inside the `src` folder of a ROS 2 workspace. You need `ros_gz_sim`, `ros_gz_bridge` and `rtabmap_ros` (for example `sudo apt install ros-humble-rtabmap-ros`).

```bash
cd ~/robocon
source /opt/ros/humble/setup.bash
colcon build --packages-select r2
source install/setup.bash

# Terminal 1: simulation, bridge and GUI control
ros2 launch r2 r2_master_launch.py

# Terminal 2: visual SLAM
ros2 launch r2 visual_slam.py

# Terminal 3: waypoint navigation (use the executable name set in your package)
ros2 run r2 tracked_waypoint_navigator.py
```

If ROS says the package `r2` is not found, source `install/setup.bash` of this workspace in the current terminal.

## R1: Weapon assembly control

R1 is a mobile manipulator simulated in Gazebo (a base that can strafe, a scissor lift and a UR3 arm). I built the keyboard control for the base and a GUI panel for the lift and arm.

Demo video: https://youtu.be/Gi78v4X0cZA

See [`r1/`](r1) for the code and run instructions.

## Author

P Hareesh Kumar, B.E. Mechatronics, HICET, Coimbatore.
Portfolio: https://7hareesh7.github.io

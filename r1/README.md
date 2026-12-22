# R1: Weapon Assembly Control

R1 is a mobile manipulator simulated in Gazebo: a base that can drive and strafe, a scissor lift and a UR3 arm. These are the controls I built to carry out the weapon assembly from the laptop.

Demo video: https://youtu.be/Gi78v4X0cZA

[![Robocon R1 demo](https://img.youtube.com/vi/Gi78v4X0cZA/hqdefault.jpg)](https://youtu.be/Gi78v4X0cZA)

## Files

| File | What it does |
|------|--------------|
| `r1_master_launch.py` | Starts the Gazebo world, the ROS-Gazebo bridge, the base keyboard control (in an xterm window) and the arm control panel |
| `robot_r1_base_control.py` | Keyboard control of the base. Publishes `geometry_msgs/Twist` on `/r1/cmd_vel` |
| `robot_r1_ur3_control.py` | Tkinter control panel with sliders for the scissor lift and the arm joints. Publishes a `std_msgs/Float64` command for each joint |

## Base keyboard control

| Key | Action |
|-----|--------|
| W / S | Forward / backward (0.5 m/s) |
| A / D | Turn left / right (1.0 rad/s) |
| Q / E | Strafe left / right (0.5 m/s) |
| Space | Stop |
| Ctrl+C | Quit and stop the robot |

## Arm control panel

Sliders send commands to the R1 joints in the simulation:

| Joint | Range | Topic |
|-------|-------|-------|
| Scissor lift | 0 to 0.5 m | `/model/mobile_manipulator_r1/lift_cmd` |
| Shoulder pan | -3.14 to 3.14 rad | `/model/mobile_manipulator_r1/shoulder_pan_cmd` |
| Shoulder lift | -3.14 to 3.14 rad | `/model/mobile_manipulator_r1/shoulder_lift_cmd` |
| Elbow | -3.14 to 3.14 rad | `/model/mobile_manipulator_r1/elbow_cmd` |
| Wrist 1 | -3.14 to 3.14 rad | `/model/mobile_manipulator_r1/wrist_1_cmd` |

Each slider and the "Reset All Joints to Zero" button have reset buttons.

## Run

You need ROS 2 Humble, Gazebo (`gz sim`), `ros_gz_bridge`, `xterm` and `python3-tk`. From the root of this repository:

```bash
source /opt/ros/humble/setup.bash
ros2 launch r1/r1_master_launch.py
```

The launch file loads the world (`r2/world/model.sdf`) and the bridge config (`r2/config/bridge_config.yaml`) from the `r2` folder.

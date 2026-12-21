# RGBD Camera Depth Integration for Spear Head Detection

## Overview
This package provides ROS2 nodes and launch files to integrate depth information from Gazebo RGBD camera for spear head detection.

## Files Provided

1. **spear_head_detector_with_depth.py** - Enhanced detector with depth support
2. **camera_bridge.launch.py** - Simple camera bridge launch file
3. **spear_detection_launch.py** - Launch file for detector + bridge
4. **full_simulation_launch.py** - Complete simulation launch (Gazebo + bridge + detector)

## Setup Instructions

### Step 1: Install Required Packages

```bash
sudo apt update
sudo apt install ros-humble-ros-gz-bridge ros-humble-rqt-image-view
```

### Step 2: Copy Files to Your Package

```bash
# Navigate to your package
cd ~/robocon/src/r2

# Create launch directory if it doesn't exist
mkdir -p launch

# Copy launch files
cp camera_bridge.launch.py launch/
cp spear_detection_launch.py launch/
cp full_simulation_launch.py launch/

# Copy the detector script
cp spear_head_detector_with_depth.py scripts/
chmod +x scripts/spear_head_detector_with_depth.py
```

### Step 3: Update CMakeLists.txt

Add to your `CMakeLists.txt`:

```cmake
# Install launch files
install(DIRECTORY
  launch
  DESTINATION share/${PROJECT_NAME}/
)

# Install scripts
install(PROGRAMS
  scripts/spear_head_detector_with_depth.py
  DESTINATION lib/${PROJECT_NAME}
)
```

### Step 4: Update package.xml

Add dependencies to your `package.xml`:

```xml
<depend>rclpy</depend>
<depend>sensor_msgs</depend>
<depend>geometry_msgs</depend>
<depend>cv_bridge</depend>
<depend>ros_gz_bridge</depend>
```

### Step 5: Build Your Package

```bash
cd ~/robocon
colcon build --packages-select r2
source install/setup.bash
```

## Usage

### Option 1: Run Bridge and Detector Separately

**Terminal 1** - Start Gazebo:
```bash
gz sim -r /home/hareesh/robocon/src/r2/world/model.sdf
```

**Terminal 2** - Run the camera bridge:
```bash
source ~/robocon/install/setup.bash
ros2 launch r2 camera_bridge.launch.py
```

**Terminal 3** - Run the detector:
```bash
source ~/robocon/install/setup.bash
ros2 run r2 spear_head_detector_with_depth.py
```

### Option 2: Run Bridge + Detector Together

**Terminal 1** - Start Gazebo:
```bash
gz sim -r /home/hareesh/robocon/src/r2/world/model.sdf
```

**Terminal 2** - Run bridge and detector:
```bash
source ~/robocon/install/setup.bash
ros2 launch r2 spear_detection_launch.py
```

### Option 3: Run Everything at Once

```bash
source ~/robocon/install/setup.bash
ros2 launch r2 full_simulation_launch.py
```

## Verify Topics

After launching, verify the topics are available:

```bash
ros2 topic list
```

You should see:
- `/rgbd_camera/image` - RGB image
- `/rgbd_camera/depth_image` - Depth image
- `/rgbd_camera/camera_info` - Camera parameters
- `/spear_head_detection/output` - Detection visualization
- `/spear_head_detection/position` - 3D position of spear (if detected)

## View the Output

### View Detection Image:
```bash
ros2 run rqt_image_view rqt_image_view /spear_head_detection/output
```

### View Depth Image:
```bash
ros2 run rqt_image_view rqt_image_view /rgbd_camera/depth_image
```

### Monitor Detection Info:
```bash
ros2 topic echo /spear_head_detection/position
```

## Troubleshooting

### Issue: No depth_image topic

**Check Gazebo topic:**
```bash
gz topic -l | grep depth
```

**Possible Gazebo depth topics:**
- `/rgbd_camera/depth_image`
- `/camera/depth_image`
- `/depth`

Update the topic name in `camera_bridge.launch.py` line 20 to match.

### Issue: Depth values are all zeros

Check your camera sensor in URDF/SDF. Ensure it has:
```xml
<sensor name="rgbd_camera" type="depth_camera">
  <!-- or type="rgbd_camera" -->
</sensor>
```

### Issue: Bridge not working

Check if ros_gz_bridge is installed:
```bash
ros2 pkg list | grep ros_gz_bridge
```

If not installed:
```bash
sudo apt install ros-humble-ros-gz-bridge
```

### Issue: Python script not executable

```bash
chmod +x ~/robocon/src/r2/scripts/spear_head_detector_with_depth.py
```

## Expected Output

When a spear is detected, you should see:

**Console Log:**
```
[INFO] [spear_head_detector]: Spear - Center: (320, 240), Depth: 1.234m
```

**On Image:**
```
spear: (320, 240) D:1.234m
```

## Camera Calibration (Optional)

For accurate 3D coordinates, you may need to calibrate your camera. The current implementation uses approximate focal length (500 pixels). Update this in the script based on your camera parameters from `/rgbd_camera/camera_info`.

## Additional Features

The enhanced detector includes:
- ✅ Depth measurement at detection center
- ✅ 5x5 window averaging for noise reduction
- ✅ Invalid depth filtering (NaN, inf, zero)
- ✅ 3D position publishing (PointStamped)
- ✅ Visual depth overlay on image
- ✅ Separate detection for fist, palm, and spear

## Questions?

Check your Gazebo sensor configuration in your URDF/SDF files to ensure the depth camera is properly configured.

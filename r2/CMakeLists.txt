cmake_minimum_required(VERSION 3.8)
project(r2)

# --------------------
# Compiler warnings
# --------------------
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# --------------------
# Find dependencies
# --------------------
find_package(ament_cmake REQUIRED)

# --------------------
# Install Python GUI script as executable
# --------------------
install(PROGRAMS
  launch/robot_r2.py
  DESTINATION lib/${PROJECT_NAME}
)

# --------------------
# Install directories (only those that exist)
# --------------------
install(DIRECTORY
  launch
  config
  world
  DESTINATION share/${PROJECT_NAME}
)
# Install launch files
install(DIRECTORY
  launch
  DESTINATION share/${PROJECT_NAME}/
)

# Install scripts
install(PROGRAMS
  launch/spear_head_detector_with_depth.py
  DESTINATION lib/${PROJECT_NAME}
)
# NOTE: Removed 'description' from install list since it doesn't exist
# Only install directories that are actually present in your package

install(PROGRAMS
  launch/tracked_waypoint_navigator.py
  DESTINATION lib/${PROJECT_NAME}
)
# --------------------
# Required macro
# --------------------
ament_package()

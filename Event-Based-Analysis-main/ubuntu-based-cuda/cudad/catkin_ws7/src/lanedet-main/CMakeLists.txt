cmake_minimum_required(VERSION 3.0.2)
project(lanedet-main)

find_package(catkin REQUIRED COMPONENTS
  roscpp
  sensor_msgs
  cv_bridge
)

catkin_package()

include_directories(
  ${catkin_INCLUDE_DIRS}
)

catkin_install_python(PROGRAMS
  #scripts/infer.py
  scripts/tools/detect.py
  scripts/main_node.py
  scripts/lane_detection_node.py
  scripts/horizontal_detection_node.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)


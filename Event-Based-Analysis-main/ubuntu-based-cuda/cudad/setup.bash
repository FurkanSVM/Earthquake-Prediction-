#!/bin/bash

#cd catkin_ws6/src/lane_detection/scripts/lib/nms/
cd catkin_ws7/src/lane_detection/scripts/lib/nms/
#python3 setup.py install
source /opt/ros/noetic/setup.bash
#cd /data/catkin_ws6/
#catkin_make
cd /data/catkin_ws7/
catkin_make
source ./devel/setup.bash
cp -f /data/.bashrc /root/
export ROS_MASTER_URI=http://192.168.1.110:11311
export ROS_IP=192.168.1.110
cd /data/lanedet-main/
python setup.py build develop

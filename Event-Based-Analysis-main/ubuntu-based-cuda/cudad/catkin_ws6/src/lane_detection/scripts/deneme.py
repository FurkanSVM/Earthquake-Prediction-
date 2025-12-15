#!/usr/bin/env python3

import rospy
import math
from std_msgs.msg import Float64, Float64MultiArray


def publish_steering_angle(angle, vel):
    pub = rospy.Publisher(
        "/rbcar/left_steering_joint_controller/command",
        Float64,
        queue_size=10,
        latch=True,
    )
    pub2 = rospy.Publisher(
        "/rbcar/right_steering_joint_controller/command",
        Float64,
        queue_size=10,
        latch=True,
    )

    pub3 = rospy.Publisher(
        "/rbcar/left_rear_axle_controller/command", Float64, queue_size=10, latch=True
    )
    pub4 = rospy.Publisher(
        "/rbcar/left_front_axle_controller/command", Float64, queue_size=10, latch=True
    )
    pub5 = rospy.Publisher(
        "/rbcar/right_rear_axle_controller/command", Float64, queue_size=10, latch=True
    )
    pub6 = rospy.Publisher(
        "/rbcar/right_front_axle_controller/command", Float64, queue_size=10, latch=True
    )

    msg = Float64()

    second_msg = Float64()

    temp1 = angle
    temp2 = 0
    if angle == 0:
        temp2 = 0
    else:
        temp2 = abs(angle) / angle * math.atan(1 / (1 / math.tan(abs(angle)) + 2))

    if angle >= 0:
        msg.data = temp1
        second_msg.data = temp2
    else:
        msg.data = temp2
        second_msg.data = temp1

    msg2 = Float64()
    msg2.data = vel

    second_msg2 = Float64()
    second_msg2.data = vel * math.sin(msg.data) / math.sin(second_msg.data)

    msg2 = Float64()
    second_msg2 = Float64()

    temp3 = vel

    if angle >= 0:
        temp4 = vel * math.sin(msg.data) / math.sin(second_msg.data)
        msg2.data = temp3
        second_msg2.data = temp4
    else:
        temp4 = vel * math.sin(second_msg.data) / math.sin(msg.data)
        msg2.data = temp4
        second_msg2.data = temp3

    rospy.loginfo(f"Publishing angle: {angle}")
    rospy.loginfo(f"Publishing velocity: {vel}")

    pub.publish(msg)
    pub2.publish(second_msg)

    pub3.publish(msg2)
    pub4.publish(msg2)
    pub5.publish(second_msg2)
    pub6.publish(second_msg2)

    rospy.sleep(0.5)


# while(1):
#    publish_steering_angle(-45, -5)


def callback(arr):
    y1 = arr.data[-1]
    x1 = arr.data[-2]

    y2 = arr.data[-9]
    x2 = arr.data[-10]

    m = (y2 - y1) / (x2 - x1)

    angle = -(x1 - 0.5) - 1 / m / 2
    publish_steering_angle(angle, -0.3)
    print("published!!!!")


rospy.init_node("steering_angle_publisher", anonymous=True)
rospy.Subscriber("lane_coordinates", Float64MultiArray, callback)
rospy.spin()

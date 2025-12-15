#!/usr/bin/env python3
import rospy
import math
from smart_can_msgs import (
    rc_unittoOmux,
    RC_THRT_DATA,
    AUTONOMOUS_SteeringMot_Control,
    FeedbackSteeringAngle,
    FB_VehicleSpeed,
)
from std_msgs.msg import Float64, Float64MultiArray


continue_signal = 1
right = 1
fake_angle = 0
angle = 0
vel = 0


def publish_steering_angle(angle_command, vel_command):
    global angle, vel
    if angle_command > 1.7:
        angle_command = 1.7
    elif angle_command < -1.7:
        angle_command = -1.7

    angle = angle_command
    vel = vel_command


def callback(arr):
    global continue_signal, right
    if continue_signal == 0:
        return
    arr = arr.data
    if len(arr) >= 12:
        temp = [arr[i] for i in range(len(arr)) if i % 4 == 0]
        max = sorted(temp)[-1]
        min = sorted(temp)[0]
        temp.remove(max)
        temp.remove(min)
        second_max = sorted(temp)[-1]
        second_min = sorted(temp)[0]

        index = 0
        second_index = 0

        # if(right == 1):
        #    index = arr.index(max)
        #    second_index = arr.index(second_max)
        # elif(right == 0):
        #    index = arr.index(min)
        #    second_index = arr.index(second_min)
        left_slope = (arr[arr.index(min) + 1] - arr[arr.index(min) + 3]) / (
            arr[arr.index(min)] - arr[arr.index(min) + 2]
        )
        right_slope = (arr[arr.index(max) + 1] - arr[arr.index(max) + 3]) / (
            arr[arr.index(max)] - arr[arr.index(max) + 2]
        )

        if abs(right_slope) < abs(left_slope):
            index = arr.index(min)
            second_index = arr.index(second_min)
        else:
            index = arr.index(max)
            second_index = arr.index(second_max)

        x1f = arr[index]
        y1f = arr[index + 1]

        x2f = arr[index + 2]
        y2f = arr[index + 3]

        x1s = arr[second_index]
        y1s = arr[second_index + 1]

        x2s = arr[second_index + 2]
        y2s = arr[second_index + 3]

        #        x1f = arr[0]
        #        y1f = arr[1]
        #
        #        x2f = arr[2]
        #        y2f = arr[3]
        #
        #        x1s = arr[4]
        #        y1s = arr[5]
        #
        #        x2s = arr[6]
        #        y2s = arr[7]

        x1 = (x1f + x1s) / 2
        y1 = (y1f + y1s) / 2

        x2 = (x2f + x2s) / 2
        y2 = (y2f + y2s) / 2

        m = (y2 - y1) / (x2 - x1)

        angle = -(x1 - 0.5) - 1 / m
        publish_steering_angle(angle, -4.0)
        # publish_steering_angle(0.0, -0.5)
        print("published!!!!")

    elif len(arr) == 8:
        temp = [arr[i] for i in range(len(arr)) if i % 4 == 0]
        max = sorted(temp)[-1]
        temp.remove(max)
        second_max = sorted(temp)[-1]

        index = arr.index(max)
        second_index = arr.index(second_max)

        x1f = arr[index]
        x2f = arr[index + 2]
        y1f = arr[index + 1]

        y2f = arr[index + 3]

        x1s = arr[second_index]
        y1s = arr[second_index + 1]

        x2s = arr[second_index + 2]
        y2s = arr[second_index + 3]

        #        x1f = arr[0]
        #        y1f = arr[1]
        #
        #        x2f = arr[2]
        #        y2f = arr[3]
        #
        #        x1s = arr[4]
        #        y1s = arr[5]
        #
        #        x2s = arr[6]
        #        y2s = arr[7]

        x1 = (x1f + x1s) / 2
        y1 = (y1f + y1s) / 2

        x2 = (x2f + x2s) / 2
        y2 = (y2f + y2s) / 2

        m = (y2 - y1) / (x2 - x1)

        angle = -(x1 - 0.5) - 1 / m
        publish_steering_angle(angle, -4.0)
        # publish_steering_angle(0.0, -0.5)
        print("published!!!!")

    elif len(arr) == 4:
        x1f = arr[0]
        y1f = arr[1]

        x2f = arr[2]
        y2f = arr[3]

        x1 = x1f
        y1 = y1f

        x2 = x2f
        y2 = y2f

        m = (y2 - y1) / (x2 - x1)

        angle = -(x1 - 0.5) - 1 / m
        angle = angle
        publish_steering_angle(angle, -4.0)
        # publish_steering_angle(0.0, -0.5)
        print("published!!!!")
    elif len(arr) == 0:
        publish_steering_angle(0.0, -4.0)
        # publish_steering_angle(0.0, -0.5)
        print("published!!!!")


def callback2(signal):
    global continue_signal

    # global last_time
    # current_time = rospy.get_time()
    # if(current_time - last_time  < 5.0):
    #    return
    # last_time = current_time
    print("stopped")
    continue_signal = 0
    publish_steering_angle(signal.data, -4.0)
    rospy.sleep(4.0)
    continue_signal = 1


def callback3(laser_msg):
    global right, fake_angle


# Eğer bu direksiyon açısı sensörü hızlı mesaj göndermiyorsa açı-hız gönderme kodunun tamamen değişmesi gerekebilir.
def callback_steering_angle(message):
    global angle

    steering_angle = message.FeedBackSteeringAngle
    # Bunun veri tipiyle ilgili bir şey yazılmamış, ben kodu sanki derece cinsinde - ve +'lı olarak veriyor diye düşünerek yazdım, düzeltilmesi gerekiyor olabilir.

    angle_publisher = rospy.Publisher(
        "/beemobs/RC_THRT_DATA", RC_THRT_DATA, queue_size=1, latch=True
    )

    degree_angle = angle / math.pi * 180

    temp = degree_angle - steering_angle
    # Burada sol eksi derece sağ artı derece olarak kabul ettim. Değişitirilmesi gerekebilir.

    if temp > 120:
        temp = 120
    elif temp < -120:
        temp = -120
    temp = temp + 128

    angle_msg = RC_THRT_DATA()
    angle_msg.SteeringMot_EN = 1
    angle_msg.AUTONOMOUS_Steering_Mot_PWM = temp

    angle_publisher.publish(angle_msg)


def callback_velocity(message):
    global vel
    vel_publisher = rospy.Publisher(
        "/beemobs/AUTONOMOUS_SteeringMot_Control",
        AUTONOMOUS_SteeringMot_Control,
        queue_size=1,
        latch=True,
    )
    vel_message = AUTONOMOUS_SteeringMot_Control()

    if message.FB_ReelVehicleSpeeed_KMh < vel:
        vel_message.RC_THRT_PEDAL_PRESS = 0
        vel_message.RC_THRT_PEDAL_POSITION = 60
    else:
        vel_message.RC_THRT_PEDAL_PRESS = 1
        vel_message.RC_THRT_PEDAL_POSITION = 50

    vel_publisher.publish(vel_message)


def main():
    rospy.init_node("main_node", anonymous=True)
    last_time = rospy.get_time()
    ignition_publisher = rospy.Publisher(
        "/beemobs/rc_unittoOmux", rc_unittoOmux, queue_size=1, latch=True
    )

    start_msg = rc_unittoOmux()

    start_msg.RC_Ignition = 1
    start_msg.RC_SelectionGear = 1
    start_msg.RC_HighBeam = 0
    start_msg.RC_LowBeam = 0
    start_msg.RC_DRL = 0
    start_msg.SignalStatus = 0
    start_msg.AUTONOMOUS_DOOR_CLOSE = 0
    start_msg.AUTONOMOUS_DOOR_OPEN = (
        1  # BUNUN 0 DA OLMASI GEREKİYOR OLABİLİR BAKILMASI LAZIM
    )
    start_msg.RC_ReverseLight = 0
    start_msg.RC_InteriorLight = 0
    start_msg.RC_WindowResintance = (
        0  # BURADA RESISTANCE YANLIŞ YAZILMIŞ OLAİBLİR DÖKÜMANDA
    )
    start_msg.RC_BrakeLight = 0
    start_msg.AUTONOMOUS_EMERGENCY = 0

    ignition_publisher.publish(start_msg)

    rospy.Subscriber(
        "/beemobs/FeedbackSteeringAngle",
        FeedbackSteeringAngle,
        callback_steering_angle,
        queue_size=1,
    )
    rospy.Subscriber(
        "/beemobs/FB_VehicleSpeed", FB_VehicleSpeed, callback_velocity, queue_size=1
    )
    rospy.Subscriber("lane_coordinates", Float64MultiArray, callback, queue_size=1)
    rospy.Subscriber("stop_signal_node", Float64, callback2, queue_size=1)
    # rospy.Subscriber('/scan', LaserScan, callback3, queue_size=1)
    rospy.spin()


if __name__ == "__main__":
    main()

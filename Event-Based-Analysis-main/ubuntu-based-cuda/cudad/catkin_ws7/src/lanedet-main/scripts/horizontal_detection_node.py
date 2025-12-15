#!/usr/bin/env python3

import cv2
import math
import numpy as np
import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from std_msgs.msg import Float64

i = 0


def detect_horizontal_lanes(image):
    global pub, last_time, i

    current_time = rospy.get_time()
    if i == 1 and current_time - last_time < 8.5:
        return
    i = 0
    last_time = current_time

    # Convert ROS Image message to OpenCV format
    bridge = CvBridge()
    frame = bridge.imgmsg_to_cv2(image, desired_encoding="bgr8")

    # Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Apply Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Edge detection
    edges = cv2.Canny(blurred, 50, 150)

    # Define a mask for the region of interest
    height, width = edges.shape
    mask = np.zeros_like(edges)
    polygon = np.array(
        [[0, height], [width, height], [width, height // 2], [0, height // 2]], np.int32
    )
    cv2.fillPoly(mask, [polygon], 255)

    # Apply the mask to the edges
    masked_edges = cv2.bitwise_and(edges, mask)

    # Hough Line Transform
    lines = cv2.HoughLinesP(
        masked_edges, 1, np.pi / 180, threshold=50, minLineLength=100, maxLineGap=10
    )

    # Draw detected lines on the frame
    if lines is not None:
        # xa, ya, xb, yb = lines[0][0]

        # print("x1:",xa, " y1:", ya, " x2:", xb, " y2:", yb)

        closest = [0, 0, 0, 0]

        for line in lines:
            x1, y1, x2, y2 = line[0]
            # Calculate the angle of the line
            angle = np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi

            # Filter for horizontal lines (angle close to 0 or 180 degrees)
            if abs(angle) < 6:
                cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                if y2 > closest[3]:
                    closest = line[0]

        print(
            "x1:",
            closest[0],
            " y1:",
            closest[1],
            " x2:",
            closest[2],
            " y2:",
            closest[3],
        )
        # if(closest[3]>450 and closest[3]<460 and  closest[2]<640)
        if closest[3] > 490 and closest[3] < 500 and closest[2] < 640:
            msg = Float64()
            msg.data = 0.65
            rospy.sleep(3.5)
            # rospy.sleep(2.5)
            pub.publish(msg)
            rospy.sleep(4.0)
            i = 1
        elif closest[3] > 490 and closest[3] < 500 and closest[2] > 640:
            msg = Float64()
            msg.data = -0.85
            rospy.sleep(3.5)
            pub.publish(msg)
            rospy.sleep(4.0)
            i = 1
    # Display the resulting frame
    cv2.imshow("Frame", frame)
    cv2.waitKey(1)


def image_callback(image):
    detect_horizontal_lanes(image)


def main():
    global pub, last_time
    rospy.init_node("horizontal_lane_detection_node", anonymous=True)
    last_time = rospy.get_time()
    pub = rospy.Publisher("stop_signal_node", Float64, queue_size=1, latch=True)
    rospy.Subscriber("/image_raw", Image, image_callback, queue_size=1)
    rospy.Subscriber(
        "/zed2/zed_node/rgb/image_rect_color", Image, image_callback, queue_size=1
    )
    rospy.spin()


if __name__ == "__main__":
    main()

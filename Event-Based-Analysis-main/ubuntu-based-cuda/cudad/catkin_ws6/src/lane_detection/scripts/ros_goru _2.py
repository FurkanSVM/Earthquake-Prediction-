#!/usr/bin/env python3
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import logging
import argparse

import cv2
import torch
import numpy as np

from lib.config import Config
from lib.runner import Runner
from lib.experiment import Experiment

import rospy
from sensor_msgs.msg import Image
from std_msgs.msg import Float64MultiArray
from cv_bridge import CvBridge, CvBridgeError

EXP_NAME = "deney3"
EPOCH = 100

bridge = CvBridge()


def draw_annotation(pred, img, pad=0):
    img_h, img_w, _ = img.shape

    if pad > 0:
        img_pad = np.zeros((img_h + 2 * pad, img_w + 2 * pad, 3), dtype=np.uint8)
        img_pad[pad:-pad, pad:-pad, :] = img
        img = img_pad

    i = 0
    for lane in pred:
        i += 1

        print("-------------------------")
        print(lane)
        print("-------------------------")

        msg = Float64MultiArray()
        arr = []
        for x in lane.points:
            arr.append(x[0])
            arr.append(x[1])
        msg.data = arr
        pub.publish(msg)

        if i == 2:
            break
        points = lane.points
        points[:, 0] *= img_w
        points[:, 1] *= img_h
        points = points.round().astype(int)
        points += pad
        for curr_p, next_p in zip(points[:-1], points[1:]):
            img = cv2.line(
                img, tuple(curr_p), tuple(next_p), color=(0, 255, 0), thickness=3
            )
    return img


def image_callback(ros_img):
    global last_time

    current_time = rospy.get_time()
    if current_time - last_time < 2.5:
        return

    last_time = current_time

    try:
        img = bridge.imgmsg_to_cv2(ros_img, "bgr8")
    except CvBridgeError as e:
        rospy.logerr(f"Failed to convert image: {e}")
        return

    img = cv2.resize(img, (640, 360))
    img = torch.tensor(img).permute(2, 0, 1).float()

    if torch.cuda.is_available():
        img = img.to("cuda")

    exp = Experiment(EXP_NAME, mode="test")
    cfg_path = exp.cfg_path
    cfg = Config(cfg_path)

    model = cfg.get_model()
    model.load_state_dict(exp.get_epoch_model(EPOCH))

    # model = model.to('cuda' if torch.cuda.is_available() else 'cpu')
    # model.eval()

    device = torch.device("cuda")
    model = model.to(device)

    with torch.no_grad():
        output = model.forward(img[None, ...])
        prediction = model.decode(output, as_lanes=True)

    lane = prediction[0][0]

    print("-------------------------")
    print(lane)
    print("-------------------------")
    msg = Float64MultiArray()
    arr = []
    for x in lane.points:
        arr.append(x[0])
        arr.append(x[1])
    msg.data = arr
    pub.publish(msg)

    # img = (img.cpu().permute(1, 2, 0).numpy()).astype(np.uint8)
    # img = draw_annotation(prediction[0], img)
    # cv2.imwrite("output.jpg", img)

    # rospy.sleep(1)


def main():
    global last_time
    rospy.init_node("lane_detection_node", anonymous=True)

    last_time = rospy.get_time()

    rospy.Subscriber("/image_raw", Image, image_callback)
    rospy.spin()


if __name__ == "__main__":
    pub = rospy.Publisher(
        "lane_coordinates", Float64MultiArray, latch=True, queue_size=10
    )
    main()

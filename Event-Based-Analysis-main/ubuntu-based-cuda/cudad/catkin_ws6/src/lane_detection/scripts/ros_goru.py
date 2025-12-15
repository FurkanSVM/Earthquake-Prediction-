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

    # Pad image if needed
    if pad > 0:
        img_pad = np.zeros((img_h + 2 * pad, img_w + 2 * pad, 3), dtype=np.uint8)
        img_pad[pad:-pad, pad:-pad, :] = img
        img = img_pad

    # Draw predictions
    i = 0

    msg = Float64MultiArray()
    arr = []

    for lane in pred:
        i += 1

        points = lane.points

        arr.append(points[-1][0])
        arr.append(points[-1][1])

        arr.append(points[-5][0])
        arr.append(points[-5][1])

        points[:, 0] *= img_w
        points[:, 1] *= img_h
        points = points.round().astype(int)
        points += pad
        for curr_p, next_p in zip(points[:-1], points[1:]):
            img = cv2.line(
                img,
                tuple(curr_p),
                tuple(next_p),
                color=(0, 255, 0),  # example color for predictions
                thickness=3,
            )
    msg.data = arr
    pub.publish(msg)
    return img


def image_callback(ros_img):
    global last_time

    current_time = rospy.get_time()
    if current_time - last_time < 1.5:
        return

    last_time = current_time

    try:
        img = bridge.imgmsg_to_cv2(ros_img, "bgr8")
    except CvBridgeError as e:
        rospy.logerr(f"Failed to convert image: {e}")
        return

    height, width, _ = img.shape

    crop_percent = 0.10
    left_crop = int(width * crop_percent)
    right_crop = width - int(width * crop_percent)
    img = img[:, left_crop:right_crop]

    img = cv2.resize(img, (640, 360))
    img = torch.tensor(img)
    # img = torch.transpose(img,0,1)
    img = img.permute(2, 0, 1)

    img = img.float()

    if torch.cuda.is_available():
        img = img.to("cuda")

    img = img[None, ...]

    exp = Experiment(EXP_NAME, mode="test")
    cfg_path = exp.cfg_path
    cfg = Config(cfg_path)

    test_parameters = cfg.get_test_parameters()
    model = cfg.get_model()
    model.load_state_dict(exp.get_epoch_model(EPOCH))

    # model = model.to('cuda' if torch.cuda.is_available() else 'cpu')
    # model.eval()

    device = torch.device("cuda")
    model = model.to(device)

    with torch.no_grad():
        img = img.to(device)
        output = model(img, **test_parameters)
        prediction = model.decode(output, as_lanes=True)
        print("prediction number: ", len(prediction[0]))
        img = (img[0].cpu().permute(1, 2, 0).numpy() * 255).astype(np.uint8)
        img = draw_annotation(prediction[0], img)
        # cv .imshow("lol",img)
        # cv .waitKey(0)
        cv2.imwrite("output.jpg", img)


def main():
    global last_time
    rospy.init_node("lane_detection_node", anonymous=True)

    last_time = rospy.get_time()

    rospy.Subscriber("/image_raw", Image, image_callback, queue_size=1)
    rospy.spin()


if __name__ == "__main__":
    pub = rospy.Publisher(
        "lane_coordinates", Float64MultiArray, latch=True, queue_size=1
    )
    main()

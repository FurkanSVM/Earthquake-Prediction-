#!/usr/bin/env python3

import numpy as np
import torch
import cv2
import os
import os.path as osp
import argparse
from lanedet.datasets.process import Process
from lanedet.models.registry import build_net
from lanedet.utils.config import Config
from lanedet.utils.visualization import imshow_lanes
from lanedet.utils.net_utils import load_network
from pathlib import Path
from tqdm import tqdm
import rospy
from sensor_msgs.msg import Image
from std_msgs.msg import Float64MultiArray
from cv_bridge import CvBridge, CvBridgeError

detect_instance = None


class Detect(object):
    def __init__(self, cfg):
        self.cfg = cfg
        self.processes = Process(cfg.val_process, cfg)
        self.net = build_net(self.cfg)
        self.net = torch.nn.parallel.DataParallel(
            self.net, device_ids=range(1)
        ).cuda()  # Use CUDA
        self.net.eval()
        load_network(self.net, self.cfg.load_from)
        self.bridge = CvBridge()

    def preprocess(self, img):
        ori_img = img
        img = ori_img[self.cfg.cut_height :, :, :].astype(np.float32)
        data = {"img": img, "lanes": []}
        data = self.processes(data)
        if not isinstance(data["img"], torch.Tensor):
            data["img"] = (
                torch.from_numpy(data["img"]).unsqueeze(0).cuda()
            )  # Ensure the image tensor is on CUDA
        else:
            data["img"] = data["img"].unsqueeze(0).cuda()
        data.update({"ori_img": ori_img})
        return data

    def inference(self, data):
        with torch.no_grad():
            # output = self.net(data['img'])  # Model forward pass
            # data['lanes'] = self.net.module.get_lanes(output)
            data = self.net(data)
            data = self.net.module.get_lanes(data)
        return data

    def show(self, data):
        out_file = self.cfg.savedir
        if out_file:
            out_file = osp.join(out_file, "output.png")
        lanes = [lane.to_array(self.cfg) for lane in data["lanes"]]

        msg = Float64MultiArray()
        arr = []
        for lane in lanes:
            points = lane

            arr.append(points[-1][0] / 1640)
            arr.append(points[-1][1] / 590)

            arr.append(points[-5][0] / 1640)
            arr.append(points[-5][1] / 590)
        msg.data = arr
        pub.publish(msg)
        print("found lanes: ", end=" ")
        print(len(lanes))

        imshow_lanes(data["ori_img"], lanes, show=self.cfg.show, out_file=out_file)

    def run(self, img):
        data = self.preprocess(img)
        data["lanes"] = self.inference(data)[0]
        if self.cfg.show or self.cfg.savedir:
            self.show(data)
        return data


def callback(ros_image):
    global detect_instance
    if detect_instance is None:
        rospy.logwarn("Detect instance is not initialized.")
        return
    try:
        cv_image = detect_instance.bridge.imgmsg_to_cv2(ros_image, "bgr8")
    except CvBridgeError as e:
        rospy.logerr(f"CvBridge Error: {e}")
        return
    detect_instance.run(cv_image)


def process(args):
    global detect_instance
    cfg = Config.fromfile(args.config)
    cfg.show = args.show
    cfg.savedir = args.savedir
    cfg.load_from = args.load_from
    detect_instance = Detect(cfg)

    # rospy.Subscriber("/image_raw", Image, callback, queue_size=1)
    rospy.Subscriber(
        "/zed2/zed_node/rgb/image_rect_color", Image, callback, queue_size=1
    )
    # topic dökümanda belirtilmemiş, bu çalışmayabilir.

    rospy.spin()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("config", help="The path of config file")
    parser.add_argument("--show", action="store_true", help="Whether to show the image")
    parser.add_argument(
        "--savedir", type=str, default=None, help="The root of save directory"
    )
    parser.add_argument(
        "--load_from", type=str, default="best.pth", help="The path of model"
    )
    args = parser.parse_args()
    rospy.init_node("lane_detection_node", anonymous=True)
    pub = rospy.Publisher(
        "lane_coordinates", Float64MultiArray, latch=True, queue_size=1
    )
    process(args)

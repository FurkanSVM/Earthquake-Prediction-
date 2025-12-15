#! /usr/bin/env python3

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


EXP_NAME = "deney3"
EPOCH = 100


def draw_annotation(pred, img, pad=0):
    img_h, img_w, _ = img.shape

    # Pad image if needed
    if pad > 0:
        img_pad = np.zeros((img_h + 2 * pad, img_w + 2 * pad, 3), dtype=np.uint8)
        img_pad[pad:-pad, pad:-pad, :] = img
        img = img_pad

    # Draw predictions
    i = 0
    for lane in pred:
        i += 1
        points = lane.points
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
    return img


def main():
    exp = Experiment(EXP_NAME, mode="test")
    cfg_path = exp.cfg_path
    cfg = Config(cfg_path)

    test_parameters = cfg.get_test_parameters()

    model = cfg.get_model()
    model.load_state_dict(exp.get_epoch_model(EPOCH))

    device = torch.device("cuda")
    model = model.to(device)

    # model.eval()

    img = cv2.imread("yeni.jpg")
    img = cv2.resize(img, (640, 360))
    img = torch.tensor(img)
    # img = torch.transpose(img,0,1)
    img = img.permute(2, 0, 1)

    img = img.float()
    if torch.cuda.is_available():
        img = img.to("cuda")

    print(img[None, ...].shape)
    img = img[None, ...]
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


if __name__ == "__main__":
    main()

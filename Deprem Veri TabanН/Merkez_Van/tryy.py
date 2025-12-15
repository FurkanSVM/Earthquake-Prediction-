import pandas as pd
from matplotlib import pyplot as plt
from statsmodels.tsa.arima.model import ARIMA
import warnings

warnings.filterwarnings("ignore")
time = 115959
interval = 4


def plus(time):
    time = str(time)
    hour = int(time[0:2])
    min = int(time[2:4])
    sec = int(time[4:])
    if sec >= (60 - interval):
        sec = sec + interval - 60
        if min == 59:
            min = 0
            hour += 1
        else:
            min += 1
    else:
        sec += interval
    print(hour)
    print(min)
    print(sec)


plus(time)

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import cumtrapz
import csv
from scipy.fft import rfft, rfftfreq
import scipy.signal as signal
import os

csv_file = "train_data.csv"
header = ["ID", "time", "pga_1", "pgv_1", "pgd_1", "freq", "epic_dist", "pga"]
with open(csv_file, mode="w", newline="") as file:
    writer = csv.writer(file)

    # Başlık satırını yazın
    writer.writerow(header)
    # Get the current working directory
    cwd = os.getcwd()

    # Get all CSV files in the current directory
    csv_files = [
        f
        for f in os.listdir(cwd)
        if f.endswith(".csv") and not f.startswith("t") and not f.startswith("m")
    ]

    # Iterate over each CSV file
    for file in csv_files:
        df = pd.read_csv(file)
        id = df.iloc[0, 0]
        id = id.split(":", 1)[1]
        id = str(int(id))
        station = df.iloc[13, 0]
        station = station.split(":", 1)[1].lstrip()
        station = str(station)
        stream = df.iloc[30, 0]
        stream = stream.split(":", 1)[1].lstrip()
        print("STRAM: ", file)
        stream = stream[-1]
        ID = id + "_" + station + "_" + stream
        date = df.iloc[1, 0]
        date = date.split(":", 1)[1].lstrip()
        date = date[-2:] + "." + date[4:6] + "." + date[0:4]
        time = df.iloc[2, 0]
        time = time.split(":", 1)[1].lstrip()
        time = time[0:2] + ":" + time[2:4] + ":" + time[4:]
        date_n_time = date + "/" + time
        epic_dist = df.iloc[23, 0]
        epic_dist = epic_dist.split(":", 1)[1].lstrip()
        epic_dist = float(epic_dist)
        epic_dist = round(epic_dist, 5)
        epic_dist = str(epic_dist)
        pga = df.iloc[38, 0]
        pga = pga.split(":", 1)[1].lstrip()
        if abs((float(pga))) < 0.6:
            continue
        intl = df.iloc[27, 0]
        interval = float(intl.split(": ")[1].strip())
        data = df.iloc[63:]

        x = []
        y = []
        x0 = interval
        sum = 0
        for i in data.iloc[:, 0]:
            a = float(i)
            y += [a]
            x += [x0]
            x0 = x0 + interval
            x0 = round(x0, 3)
            sum += a
        mean = sum / len(y)

        # Plot the actual data

        # Correct Baseline
        for data in y:
            data = data - mean

        # Highpass filter
        fs = float(1 / interval)
        cutoff = 0.1
        b, a = signal.butter(3, cutoff / (0.5 * fs), btype="high")
        filtered_data = signal.filtfilt(b, a, y)

        # Take the first 3 seconds after the threshold
        i = int(0)
        while y[i] < 0.5:
            i += 1

        pga = np.max(np.abs(filtered_data))
        pga = round(pga, 5)
        pga_1 = np.max(np.abs(filtered_data[i : i + int(3 / interval)]))

        acc_data = np.array(filtered_data)
        time = np.array(x)
        speed_data = cumtrapz(acc_data, time, initial=0)

        y = filtered_data[i : i + int(3 / interval)]
        x = x[i : i + int(3 / interval)]

        if ID == "3852_6503_E":
            print("HIGH FREQ EXAMPLE:")
            print("interval: ", interval)
            for data in y:
                print(data)
        if ID == "3852_2307_Z":
            print("LOW FREQ EXAMPLE:")
            print("interval: ", interval)
            for data in y:
                print(data)

        freq_data = acc_data[i : i + int(3 / interval)]
        yf = rfft(freq_data)
        xf = rfftfreq(len(freq_data), interval)
        for x in range(len(xf)):
            if xf[x] > 10:
                break

        maxAmp = 0.0
        for index in range(len(np.abs(yf))):
            if np.abs(yf[index]) > maxAmp and xf[index] > 0.5:
                maxAmp = np.abs(yf[index])
                freq = xf[index]
        freq = float(freq)
        freq = round(freq, 5)
        freq = str(freq)

        # Veriyi y = 0 çizgisine ortalamak
        mean_speed = np.mean(speed_data)
        centered_speed_data = speed_data - mean_speed
        # Apply filter again to the speed data

        b, a = signal.butter(3, cutoff / (0.5 * fs), btype="high")
        filtered_speed = signal.filtfilt(b, a, centered_speed_data)

        pgv_1 = np.max(np.abs(centered_speed_data[i : i + int(3 / interval)]))
        pgv_1 = round(pgv_1, 5)

        displacement = cumtrapz(filtered_speed, time, initial=0)
        pgd_1 = np.max(np.abs(displacement[i : i + int(3 / interval)]))
        pgd_1 = round(pgd_1, 5)

        pga = round(pga, 5)
        pga_1 = round(pga_1, 5)
        pgv_1 = round(pgv_1, 5)
        pgd_1 = round(pgd_1, 5)
        print("ID:", ID)
        print("pga:", pga)
        print("pga_1:", pga_1)
        print("pgv_1:", pgv_1)
        print("pgd_1:", pgd_1)
        print("freq:", freq)
        row = [ID, date_n_time, pga_1, pgv_1, pgd_1, freq, epic_dist, pga]
        if pga > pga_1:
            writer.writerow(row)

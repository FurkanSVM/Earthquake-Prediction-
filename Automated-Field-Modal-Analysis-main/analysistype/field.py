#########################################################################
#  Author: Kamer Özdemir, Çağlar Temiz
#  E-mail: kamermozdemir@gmail.com, caglar@tdg.com.tr
#  Environment: Successfully executed in python 3.8.10
#  Date: 24.06.2024
#########################################################################
#  Otomatik Saha Analiz Dosyası v2
#########################################################################

import sys
import os
import nptdms
import warnings
import pandas as pd
import json
from time import process_time
from scipy.signal import butter, filtfilt, correlate, resample
from scipy.integrate import cumtrapz
import scipy.interpolate as interpolate


# Ignore a specific warning
warnings.filterwarnings("ignore", category=RuntimeWarning)

sys.path.append("./")
from functions.frequency_domain import *
from functions.filter import *
from functions.instensity_measures import *
from functions.parameters import *
from functions.unit_correction import *
from functions.geometryplot import *
from functions.wind import *
from functions.interpolation import *
from classes.Channel import *

# from classes.Params import *


def autoFieldAnalyzer(filepath, filename):
    """
    Function for the analysis of continuous data.
    Reads tdms file with multiple channels.
    Processes the data and generates data files.
    """

    ######################################
    # Runtime counter
    analysisstart = process_time()
    ######################################

    # Change this part when it's ready - we must run the analysis if a new file is generated.

    tdms_file = nptdms.TdmsFile.read(f"{filepath}/{filename}")

    # Load parameters
    analysisparameters = json.load(open("inputs/field_input/analysis_parameters.json"))
    buildingparameters = json.load(
        open("inputs/field_input/building_parameters_nt.json")
    )

    # Loop through blocks
    for block in buildingparameters["building"]["block"]:
        # Create a dataframe to store time series inside the tdms file
        channels_df = pd.DataFrame()

        # Get all channel parameters regarding the selected block
        channelparameters = buildingparameters[block]

        # Channel names inside the block
        blockchannels = list(set(channelparameters["mainchannel"]))

        # Create arrays for modal accelerations and displacements
        mode_num = len(channelparameters["modes"])
        modal_acc_arr = np.empty(mode_num, dtype=object)

        modal_damping = np.zeros(mode_num)
        modal_freqs = np.zeros(mode_num)

        #################################################
        # Mode Loop
        #################################################
        # Loop through the group or groups inside the file
        for grouptdms in tdms_file.groups():
            group_name = str(grouptdms.name)

            # Loop through the channels inside the group
            for channeltdms in tdms_file[group_name].channels():
                # Calculate wind speed parameters if enabled
                if (
                    analysisparameters["windspeedcalculation"] == True
                    and channeltdms.name == channelparameters["windspeedchannel"]
                ):
                    winddata = channeltdms[:]
                    fs_wind = channeltdms.properties["wf_samples"]
                    df_wind = calculateWindSpeed(winddata, fs_wind)

                # Filter channels by buildingparameter unique mainchannels
                if channeltdms.name not in blockchannels:
                    continue

                # Create Channel class
                channel = Channel(channeltdms)

                # Baseline correction
                if analysisparameters["baseline"] == True:
                    channel.data = baselineCorrection(
                        channel.data,
                        analysisparameters["baselinetype"],
                        analysisparameters["baselineorder"],
                    )

                # Filter
                if analysisparameters["filter"] == True:
                    channel.data = filterRecord(
                        channel.data,
                        analysisparameters["filtertype"],
                        analysisparameters["highcut"],
                        analysisparameters["lowcut"],
                        channel.fs,
                        analysisparameters["order"],
                    )

                channel.unit_string = "g"  # Tanımlanan unit_string yanlış, ivmeölçer cihaza degree yazılmış
                channel.correction_factor, channel.unit = (
                    1,
                    "g",
                )  # accUnitCorrection(channel.unit_string, params.acc_unit)

                ######################################
                # Calculate Spectral Density
                channel.freq, channel.amp = welchMethod(
                    channel.data,
                    analysisparameters["spectrumwindowlength"],
                    analysisparameters["spectrumoverlap"],
                    channel.fs,
                    analysisparameters["spectrumscale"],
                )

                #################################################
                # Mode Loop
                #################################################
                indices = [
                    i
                    for i, item in enumerate(channelparameters["mainchannel"])
                    if item == channel.name
                ]

                for mi in range(len(indices)):
                    # Frequency resolution
                    fres = channel.freq[1] - channel.freq[0]
                    # fthresh = 0.3  # Hz from left and right seperately
                    # fthresh_ind = fthresh / fres # total number of indexes

                    # Frequency of the mode
                    target_value = channelparameters["modes"][indices[mi]]
                    mf = min(channel.freq, key=lambda x: abs(x - target_value))

                    lowcut_m = round(mf - analysisparameters["modalcutoffthresh"], 2)
                    highcut_m = round(mf + analysisparameters["modalcutoffthresh"], 2)
                    order_m = analysisparameters["modalorder"]

                    # Limit low-cut frequency to
                    if lowcut_m <= 0.1:
                        lowcut_m = 0.1

                    # Filter the Acceleration Time Series Accordingly to Mode Frequency
                    b, a = butter(
                        order_m,
                        [lowcut_m / (channel.fs / 2), highcut_m / (channel.fs / 2)],
                        btype="bandpass",
                    )
                    modal_acc = filtfilt(b, a, channel.data, method="gust")
                    modal_acc = filtfilt(b, a, modal_acc, method="gust")

                    modal_acc_arr[indices[mi]] = modal_acc

                    # Calculate Spectrum of Modal Acceleration
                    acc_freq, acc_amp = welchMethod(
                        modal_acc,
                        analysisparameters["spectrumwindowlength"],
                        analysisparameters["spectrumoverlap"],
                        channel.fs,
                        analysisparameters["spectrumscale"],
                    )

                    # Remove first 10 data points, between 0 to 0.1 Hz (This is due to sensor noise problems)
                    acc_amp = acc_amp[10:]
                    acc_freq = acc_freq[10:]

                    # Find dominant frequency and corresponding amplitude.
                    max_acc_freq = acc_freq[np.argmax(acc_amp)]
                    max_acc_amp = acc_amp[np.argmax(acc_amp)]
                    f_ampl = max_acc_amp - 3  # 3dB amplitude drop

                    # Find F1 and F2 values with 1-D Linear Interpolation
                    # Interpolate Spectrum data to find frequency at which amplitude is 3dB lower than peak amplitude on both sides of peak/dominant frequency

                    ## New Version - Piecewise Linear Interpolation is used

                    max_idx = np.argmax(acc_amp)
                    max_idx_l, max_idx_r = max_idx - 10, max_idx + 10

                    f1 = piecewise_linear_interpolation(
                        f_ampl,
                        acc_amp[max_idx_l : (max_idx + 1)],
                        acc_freq[max_idx_l : (max_idx + 1)],
                    )
                    f2 = piecewise_linear_interpolation(
                        f_ampl,
                        acc_amp[(max_idx):max_idx_r],
                        acc_freq[(max_idx):max_idx_r],
                    )

                    ## Old Version - Scipy Interpolation is removed

                    # f1 = interpolate.interp1d(  acc_amp[acc_freq < max_acc_freq],
                    #                             acc_freq[acc_freq < max_acc_freq],
                    #                             fill_value="extrapolate")(f_ampl)

                    # f2 = interpolate.interp1d(  acc_amp[acc_freq > max_acc_freq],
                    #                             acc_freq[acc_freq > max_acc_freq],
                    #                             fill_value="extrapolate")(f_ampl)

                    # Compute damping ratio
                    damping_ratio = ((abs(f2 - f1)) / (2 * max_acc_freq)) * 100

                    # Control calculated damping ratio with the default value. If calculated value exceeds the default value by %50 margin, continue with default value.
                    default_damping_ratio = channelparameters["damping"][indices[mi]]

                    if (
                        damping_ratio < 0.5 * default_damping_ratio
                        or damping_ratio > 1.5 * default_damping_ratio
                    ):
                        damping_ratio = default_damping_ratio

                    # Insert into array
                    modal_damping[indices[mi]] = round(damping_ratio, 3)
                    modal_freqs[indices[mi]] = round(max_acc_freq, 3)

                    ##################################################

                #################################################
                # Append channel data to df_time_series dataframe

                channel_df = pd.DataFrame({f"{channel.chano}": [channel]})
                channels_df = pd.concat([channel_df, channels_df], axis=1)

                #################################################

    ######################################
    analysisfinish = process_time()
    print(f"Analysis Finished!!! - {filename} - {analysisfinish - analysisstart}sec")
    ######################################

    if analysisparameters["windspeedcalculation"] == True:
        return [modal_freqs, modal_damping, df_wind]

    else:
        return [modal_freqs, modal_damping]

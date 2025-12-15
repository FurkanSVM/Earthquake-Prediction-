#########################################################################
#  Author: Kamer Özdemir
#  E-mail: kamer@tdg.com.tr - kamermozdemir@gmail.com
#  Environment: Successfully executed in python 3.8.10
#  Date: 13.11.2023
#########################################################################

import os
import sys
import nptdms
import warnings

# Ignore a specific warning (e.g., RuntimeWarning)
warnings.filterwarnings("ignore", category=RuntimeWarning)

import pandas as pd
import numpy as np
from time import process_time

sys.path.append("./")
from functions.frequency_domain import *
from functions.filter import *
from functions.instensity_measures import *
from functions.parameters import *
from functions.plotfunctions import *
from classes.Channel_old import *
from classes.Params import *


def find_indexes(lst, target_string):
    # Returns indexes with a given string value
    return [index for index, value in enumerate(lst) if value == target_string]


def ambientAnalyzer():
    """
    Function for the analysis of ambient vibration data
    Reads multiple tdms files with multiple channels/traces
    """

    # Test records
    # Select a directory
    directory = "records/ambient/emaar_se1_example"
    filenames_ambient = os.listdir(directory)

    # Filter files, only include the files with .tdms extension.
    filenames_ambient = [
        files for files in filenames_ambient if files.endswith(".tdms")
    ]

    # Read parameters file
    params = Params()
    plotparams = PlotParams()

    # File Count
    file_count = len(filenames_ambient)

    # Read tdms files
    for i in range(file_count):
        try:
            tdms_file = nptdms.TdmsFile.read(f"{directory}/{filenames_ambient[i]}")
            # Runtime counter
            analysisstart = process_time()

            # Create a dataframe to store time series inside the tdms file
            df_time_series = pd.DataFrame()

            # Empty list to hold channel directions
            cha_directions = []

            for grouptdms in tdms_file.groups():
                group_name = str(grouptdms.name)

                ######################################
                # Extract channels from first file
                # Only executes in the first iteration
                ######################################
                if i == 0:
                    cha_list = []
                    for cha in grouptdms.channels():
                        cha = str(cha).split("/")[-1][1:-2]
                        cha_list.append(cha)

                    # Convert the list to Pandas DataFrame
                    df_channels = pd.DataFrame(cha_list)
                    # Specify the file path
                    file_path_channels = "outputs/data/channels.txt"
                    # Write the DataFrame to a text file
                    df_channels.to_csv(file_path_channels, index=False, header=False)

                    if params.channelfilter == True:
                        # Filter channels if channelfilter parameter set True
                        file_path = "inputs/channels.txt"
                        filtered_channels = pd.read_csv(file_path, names=["Channels"])
                    ######################################

                # Channel Loop
                for channeltdms in tdms_file[group_name].channels():
                    # Create Channel class
                    channel = Channel(channeltdms, filtered_channels)

                    # Filter channels by input channel file
                    if ~filtered_channels["Channels"].isin([channel.name]).any():
                        continue

                    ######################################
                    # Time Series
                    ######################################
                    # Specify the directory path
                    directory_path = "outputs/figures/channel_time_series"
                    # Create the directory
                    if (
                        not os.path.exists(f"{directory_path}/X")
                        or os.path.exists(f"{directory_path}/Y")
                        or os.path.exists(f"{directory_path}/Z")
                    ):
                        os.makedirs(f"{directory_path}/X", exist_ok=True)
                        os.makedirs(f"{directory_path}/Y", exist_ok=True)
                        os.makedirs(f"{directory_path}/Z", exist_ok=True)

                    # Baseline Correction and Filtering
                    if channel.sensor_type == "Accelerometer":
                        # Append channel directions to list
                        cha_directions.append(channel.direction)

                        # Baseline correction
                        if params.baseline_state == True:
                            channel.data = baselineCorrection(
                                channel.data,
                                params.baseline_type,
                                params.baseline_order,
                            )

                            # Remove pulse-like signals
                            if params.plnoisefilter == True:
                                try:
                                    channel.data, channel.t = removePLNoisev2(
                                        channel, params
                                    )
                                except Exception as e:
                                    # Handle the exception
                                    print("Failed to execute PLNoise function!")
                                    print(f"Error type: {type(e).__name__}")
                                    print(f"Error message: {str(e)}")

                            # Filter
                            if params.filter_state == True:
                                channel.data = filterRecord(
                                    channel.data,
                                    params.filter_type,
                                    params.filter_highcut,
                                    params.filter_lowcut,
                                    channel.fs,
                                    params.filter_order,
                                )

                        elif params.baseline_state == False:
                            # Remove pulse-like signals
                            if params.plnoisefilter == True:
                                try:
                                    channel.data, channel.t = removePLNoisev2(
                                        channel, params
                                    )
                                except Exception as e:
                                    # Handle the exception
                                    print("Failed to execute PLNoise function!")
                                    print(f"Error type: {type(e).__name__}")
                                    print(f"Error message: {str(e)}")

                            # Filter
                            if params.filter_state == True:
                                channel.data = filterRecord(
                                    channel.data,
                                    params.filter_type,
                                    params.filter_highcut,
                                    params.filter_lowcut,
                                    channel.fs,
                                    params.filter_order,
                                )

                        correction_factor, unit = accUnitCorrection(
                            channel.unit_string, params.acc_unit
                        )
                        channel.unit_string = unit
                        channel.data = channel.data * correction_factor

                        # Append channel data to df_time_series dataframe
                        df_trace = pd.DataFrame({f"{channel.name}": channel.data})
                        df_time_series = pd.concat([df_trace, df_time_series], axis=1)

                        ######################################
                        # Plot Acceleration Time Series
                        if plotparams.plottimeseries == True:
                            plotAcc(channel, params, directory_path)

                    ######################################
                    # Spectrogram
                    ######################################
                    # Specify the directory path
                    directory_path = "outputs/figures/channel_spectrogram"

                    # Create the directory
                    if (
                        not os.path.exists(f"{directory_path}/X")
                        or os.path.exists(f"{directory_path}/Y")
                        or os.path.exists(f"{directory_path}/Z")
                    ):
                        os.makedirs(f"{directory_path}/X", exist_ok=True)
                        os.makedirs(f"{directory_path}/Y", exist_ok=True)
                        os.makedirs(f"{directory_path}/Z", exist_ok=True)

                    ######################################
                    # Calculate and plot Spectrogram
                    if channel.sensor_type == "Accelerometer":
                        if plotparams.plotspectrogram == True:
                            plotSpectrogram(channel, params, directory_path)

                    ######################################
                    # Spectral Density
                    ######################################
                    # Specify the directory path
                    directory_path = "outputs/figures/channel_spectrum"

                    # print(f"channel_name: {channel.name}")
                    # print(f"sensor_id: {channel.sensor_id}")
                    # print(f"sensor_type: {channel.sensor_type}")

                    # Create the directory
                    if (
                        not os.path.exists(f"{directory_path}/X")
                        or os.path.exists(f"{directory_path}/Y")
                        or os.path.exists(f"{directory_path}/Z")
                    ):
                        os.makedirs(f"{directory_path}/X", exist_ok=True)
                        os.makedirs(f"{directory_path}/Y", exist_ok=True)
                        os.makedirs(f"{directory_path}/Z", exist_ok=True)

                    # Calculate Spectral Density
                    if channel.sensor_type == "Accelerometer":
                        freq, amp = welchMethod(
                            channel.data,
                            params.spectrumwindowlenght,
                            params.spectrumoverlap,
                            channel.fs,
                            params.spectrumscale,
                        )

                        # if params.autopeakpicking == True:
                        #    peak_ind = peakPicking(amp, channel.fs, params)
                        #    print(peak_ind)

                        ######################################
                        # Plot Spectral Density
                        if plotparams.plotspectrum == True:
                            plotSpectralDensity(
                                freq, amp, channel, params, directory_path, peak_ind
                            )

                    ######################################
                    # Temparature
                    ######################################
                    if channel.sensor_type == "Temperature":
                        channel.temparature = np.mean(channel.data)

            ######################################
            # Calculate cross spectral density - SVD
            ######################################
            # Specify the directory path
            directory_path = "outputs/figures/file_svd"

            # Create the directory
            if (
                not os.path.exists(f"{directory_path}/X")
                or os.path.exists(f"{directory_path}/Y")
                or os.path.exists(f"{directory_path}/Z")
            ):
                os.makedirs(f"{directory_path}/X", exist_ok=True)
                os.makedirs(f"{directory_path}/Y", exist_ok=True)
                os.makedirs(f"{directory_path}/Z", exist_ok=True)

            # Create a file
            # Specify the file path
            # Auto calculated frequency values
            file_freq_path = "outputs/data/svdFreqs.txt"
            # Semi-Auto frequency values
            file_semi_freq_path = "outputs/data/svdSemiFreqs.txt"

            if not os.path.exists(file_freq_path):
                # If the file does not exist, open it in write mode ('w') and write to it
                with open(file_freq_path, "w") as file:
                    pass

            # Check if the file exists
            if not os.path.exists(file_semi_freq_path):
                # If the file does not exist, open it in write mode ('w') and write to it
                with open(file_semi_freq_path, "w") as file:
                    pass

            # Reverse the list to match the DataFrame
            cha_directions.reverse()
            cha_unique = list(set(cha_directions))

            for cha_dir in cha_unique:
                # Get indexes with unique channel direction
                cha_index = find_indexes(cha_directions, cha_dir)

                # Get channel names
                channel_names = df_time_series.columns

                # Use integer-based indexing to filter columns
                singular_values, freq, fres, ncha = crossSpectralDensity(
                    df_time_series.iloc[:, cha_index],
                    channel.fs,
                    params.spectrumwindowlenght,
                )

                if params.autopeakpicking == True:
                    if params.semiautopeakpicking == True:
                        ######################################
                        # Semi-Auto Peak Picking
                        ######################################
                        freq_file_path = "inputs/peakfreqs.txt"
                        semifreqs = read_csv(f"{freq_file_path}", sep=",", header=None)

                        semifreqs = semifreqs[semifreqs.iloc[:, 0] == cha_dir]
                        semifreqs = semifreqs.dropna(axis=1).iloc[:, 1:]

                        a, f = peakPickingSemi(
                            singular_values[0, 0],
                            freq,
                            semifreqs,
                            fres,
                            channel.fs,
                            params,
                        )

                        # Convert each float to a string
                        peak_freq_str = [str(round(value, 4)) for value in f]
                        # Join the strings with commas
                        peak_freq_str = ",".join(peak_freq_str)

                        # Write a new line for each frequency
                        with open(file_semi_freq_path, "a") as file:
                            file.write(
                                f"{channel.formatted_start_datetime},{cha_dir},{peak_freq_str}\n"
                            )

                        """
                        for dir_ind in range(semifreqs.shape[0]):
                                
                            dir = semifreqs.iloc[:, 0].values
                            semifreqs = semifreqs.iloc[dir_ind].dropna()[1:].values   

                            a, f = peakPickingSemi(singular_values[0, 0], freq, semifreqs, fres, channel.fs, params)
                            """

                        # Write a new line for each frequency
                        # with open(file_freq_path, "a") as file:
                        #    file.write(f"{channel.formatted_start_datetime},{cha_dir},{f}\n")

                    elif params.semiautopeakpicking == False:
                        peak_ind = peakPicking(
                            singular_values[0, 0], channel.fs, params
                        )

                        peak_freq = []
                        for ind in peak_ind:
                            peak_freq.append(freq[ind])

                        # Convert each float to a string
                        peak_freq_str = [str(round(value, 4)) for value in peak_freq]
                        # Join the strings with commas
                        peak_freq_str = ",".join(peak_freq_str)

                        # Write a new line for each frequency
                        with open(file_freq_path, "a") as file:
                            file.write(
                                f"{channel.formatted_start_datetime},{cha_dir},{peak_freq_str}\n"
                            )

                        # plotSingularValues(singular_values, freq, fres, ncha, channel_names, channel, cha_dir,
                        #                   peak_ind, params, directory_path, file_freq_path)

            """
            ######################################
            # Semi-Auto Peak Picking
            ######################################
            if params.semiautopeakpicking == True:
                freq_file_path = "inputs/peakfreqs.txt"
                semifreqs = read_csv(f"{freq_file_path}", sep=",", header=None)
                
                
                for dir_ind in range(semifreqs.shape[0]):
                    
                    dir = semifreqs.iloc[:, 0].values
                    semifreqs = semifreqs.iloc[dir_ind].dropna()[1:].values   

                    peakPickingSemi()
            """

            analysisfinish = process_time()

            print(
                f"Finished!!! - {filenames_ambient[i]} - {analysisfinish - analysisstart}sec - {i}/{file_count}"
            )
            print("##########################################################")

        except Exception as e:
            # Handle the exception
            print(f"Failed to execute file {filenames_ambient[i]}")
            print(f"Error type: {type(e).__name__}")
            print(f"Error message: {str(e)}")
            continue


# Run
ambientAnalyzer()

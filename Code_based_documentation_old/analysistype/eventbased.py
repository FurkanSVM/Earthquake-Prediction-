#########################################################################
#  Author: Kamer Özdemir
#  E-mail: kamer@tdg.com.tr - kamermozdemir@gmail.com
#  Environment: Successfully executed in python 3.8.10
#  Date: 11.12.2023
#########################################################################
#  Olay-Bazlı Analiz Dosyası
#########################################################################

import sys
import nptdms
import warnings
import pandas as pd
from time import process_time

# Ignore a specific warning
warnings.filterwarnings("ignore", category=RuntimeWarning)

sys.path.append("./")
from functions.frequency_domain import *
from functions.filter import *
from functions.instensity_measures import *
from functions.parameters import *
from functions.eventplot import *
from classes.Channel_old import *
from classes.Params import *


def eventBasedAnalyzer(filepath, filename):
    """
    Function for the analysis of event-based(earthquake) data.
    Reads tdms file with multiple channels.
    Processes the data and generates figures for the report.
    """

    # Read parameter files, generate Params class
    params = Params()

    # Read tdms file
    # try:
    if True:
        ######################################
        # Runtime counter
        analysisstart = process_time()
        ######################################

        tdms_file = nptdms.TdmsFile.read(f"{filepath}/{filename}")

        # Create a dataframe to store time series inside the tdms file
        channels_df = pd.DataFrame()

        # Empty list to hold channel directions
        cha_directions = []

        # Loop through the group or groups inside the file
        for grouptdms in tdms_file.groups():
            group_name = str(grouptdms.name)

            ######################################
            # Extract channel names
            # Writes all available channel names inside a txt file
            cha_list = []
            for cha in grouptdms.channels():
                cha_list.append(str(cha).split("/")[-1][1:-2])

            # Convert the list to Pandas DataFrame
            df_channels = pd.DataFrame(cha_list)
            # Specify the full file path
            file_path_channels = "outputs/data/channels.txt"
            # Write the DataFrame to a text file
            df_channels.to_csv(file_path_channels, index=False, header=False)
            ######################################

            ######################################
            # Filter(drop) unnecessary channels
            if params.channelfilter == True:
                # Filter channels if channelfilter parameter set True
                file_path = "inputs/channels.txt"
                filtered_channel_names = pd.read_csv(file_path, names=["Channels"])
            ######################################

            # Loop through the channels inside the group
            for channeltdms in tdms_file[group_name].channels():
                # Filter channels by input channel file
                if params.channelfilter == True:
                    if (
                        ~filtered_channel_names["Channels"]
                        .isin([channeltdms.name])
                        .any()
                    ):
                        continue

                # Create Channel class
                channel = Channel(channeltdms)

                ######################################
                # Append channel directions to list
                cha_directions.append(channel.direction)

                # Baseline correction
                if params.baseline_state == True:
                    channel.data = baselineCorrection(
                        channel.data, params.baseline_type, params.baseline_order
                    )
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

                channel.unit_string = "g"  # Tanımlanan unit_string yanlış, ivmeölçer cihaza degree yazılmış
                correction_factor, unit = accUnitCorrection(
                    channel.unit_string, params.acc_unit
                )

                channel.unit_string = unit
                channel.data = channel.data * correction_factor

                ######################################

                ######################################
                # Acceleration-Displacement Plots

                # Velocity and Displacement Integration
                channel.data_vel = TD_integration(
                    channel.data * 9.81, channel.delta, True, params
                )
                channel.data_disp = TD_integration(
                    channel.data_vel, channel.delta, True, params
                )

                # Spectral Density
                channel.freq, channel.amp = welchMethod(
                    channel.data,
                    params.spectrumwindowlenght,
                    params.spectrumoverlap,
                    channel.fs,
                    params.spectrumscale,
                )

                ######################################

                ######################################
                # Append channel data to df_time_series dataframe
                channel_df = pd.DataFrame({f"{channel.chano}": [channel]})
                channels_df = pd.concat([channel_df, channels_df], axis=1)
                ######################################

        ######################################
        # Correcting - Checking Integrity of the Data
        ######################################
        # Corrects direction of the channel
        channels_df = channelDirectionCorrection(channels_df)

        # Swaps the channels (Due to misplacements or incorrect naming)
        channels_df = channelDirectionSwap(channels_df)

        ######################################
        # Generate Figures
        ######################################
        # Map with EQ epicenter, building location, fault lines and epicenteral distance
        # mapping(params)

        # Acceleration and Displacement Time Series
        # plotAccDisp(channels_df, params)

        # Power Spectral Density from basement and top floor
        # plotBaseTopPSD(channels_df, params)

        # Horizontal Acceleration Response Spectrums with DD1-DD2-DD3-DD2 Design Spectrums
        # plotResponseSpectrum(channels_df, params)

        # Seismic Isolator Relative Displacements
        # plotBottomTopIsolator(channels_df, params, True)

        # Ground Motion Arias Intensity Levels and Significant Durations
        # plotArias(channels_df, params)

        ######################################

        ######################################
        analysisfinish = process_time()
        print(
            f"Analysis Finished!!! - {filename} - {analysisfinish - analysisstart}sec"
        )
        ######################################

    else:
        pass
    # except Exception as e:
    # Handle the exception
    #    print(f"Failed to execute file {filename}")
    #    print(f"Error type: {type(e).__name__}")
    #    print(f"Error message: {str(e)}")


# Run Function
eventBasedAnalyzer("record/", "Acc_Alarm-20231217_204738.tdms")

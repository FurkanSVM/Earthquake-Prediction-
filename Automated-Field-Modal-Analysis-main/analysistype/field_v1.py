#########################################################################
#  Author: Kamer Özdemir
#  E-mail: kamer@tdg.com.tr - kamermozdemir@gmail.com
#  Environment: Successfully executed in python 3.8.10
#  Date: 08.01.2024
#########################################################################
#  Otomatik Saha Analiz Dosyası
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
from classes.Channel_v1 import *
from classes.Params import *


def autoFieldAnalyzer(filepath, filename):
    """
    Function for the analysis of continuous data.
    Reads tdms file with multiple channels.
    Processes the data and generates data files.
    """

    # Read parameter files, generate Params class
    params = Params()

    ######################################
    # Runtime counter
    analysisstart = process_time()
    ######################################

    # Change this part when it's ready - we must run the analysis if a new file is generated.
    # filename = os.listdir(filepath)[0]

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
        # blockchannels = [cha["channelname"] for cha in channelparameters["mainchannel"]]
        blockchannels = list(set(channelparameters["mainchannel"]))

        # Create arrays for modal accelerations and displacements
        mode_num = len(channelparameters["modes"])
        modal_acc_arr = np.empty(mode_num, dtype=object)
        modal_disp_arr = np.empty(mode_num, dtype=object)
        # modal_shape = np.zeros(mode_num)
        modal_damping = np.zeros(mode_num)
        modal_freqs = np.zeros(mode_num)

        # Loop through the group or groups inside the file
        for grouptdms in tdms_file.groups():
            group_name = str(grouptdms.name)

            # Loop through the channels inside the group
            for channeltdms in tdms_file[group_name].channels():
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
                channel.correction_factor, channel.unit = accUnitCorrection(
                    channel.unit_string, params.acc_unit
                )
                ######################################

                ######################################
                # Acceleration-Displacement Data

                # Velocity and Displacement Integration
                # channel.data_vel = TD_integration2(channel.data*9.81, channel.delta, True, analysisparameters)
                # channel.data_disp = TD_integration2(channel.data_vel, channel.delta, True, analysisparameters)

                # Spectral Density
                channel.freq, channel.amp = welchMethod(
                    channel.data,
                    analysisparameters["spectrumwindowlength"],
                    analysisparameters["spectrumoverlap"],
                    channel.fs,
                    analysisparameters["spectrumscale"],
                )

                #################################################

                #################################################
                # Modal Accelerations and Modal Displacements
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
                    # print(mf)

                    lowcut_m = round(mf - analysisparameters["modalcutoffthresh"], 2)
                    highcut_m = round(mf + analysisparameters["modalcutoffthresh"], 2)
                    order_m = analysisparameters["modalorder"]
                    # filtertype = analysisparameters["filtertype"]

                    if lowcut_m <= 0.1:
                        lowcut_m = 0.1

                    # print(lowcut_m, highcut_m)

                    b, a = butter(
                        order_m,
                        [lowcut_m / (channel.fs / 2), highcut_m / (channel.fs / 2)],
                        btype="bandpass",
                    )
                    modal_acc = filtfilt(b, a, channel.data, method="gust")
                    modal_acc = filtfilt(b, a, modal_acc, method="gust")

                    modal_acc_arr[indices[mi]] = modal_acc

                    #################################################
                    # Integrate to displacement (Integrate - Baseline corrrection - bandpass)
                    modal_vel = cumtrapz(modal_acc, dx=channel.delta, initial=0)
                    modal_vel = modal_vel - np.mean(modal_vel)

                    # 0.1Hz - 10Hz order:3 defaulth for integration filtering
                    b, a = butter(
                        3,
                        [0.1 / (channel.fs / 2), 10 / (channel.fs / 2)],
                        btype="bandpass",
                    )
                    modal_vel = filtfilt(b, a, modal_vel, method="gust")

                    modal_disp = cumtrapz(modal_vel, dx=channel.delta, initial=0)
                    modal_disp = modal_disp - np.mean(modal_disp)

                    b, a = butter(
                        3,
                        [0.1 / (channel.fs / 2), 10 / (channel.fs / 2)],
                        btype="bandpass",
                    )
                    modal_disp = filtfilt(b, a, modal_disp, method="gust") * 9810

                    modal_disp_arr[indices[mi]] = modal_disp

                    #################################################
                    # Damping Ratio

                    # Spectrum Properties
                    # wlen = 120      # as second (segment uzunluğu bulunan sönümü çok hassas etkiliyor!)
                    # overlap = 2     # 2 = %50, 3 = %33 and so on

                    # Calculate FAS of modal displacements
                    disp_freq, disp_amp_raw = welchMethod(
                        modal_disp,
                        analysisparameters["spectrumwindowlength"],
                        analysisparameters["spectrumoverlap"],
                        channel.fs,
                        analysisparameters["spectrumscale"],
                    )
                    disp_amp = disp_amp_raw

                    #################################################
                    # Raw Oversampled Damping #######################
                    #################################################

                    spclen = len(disp_amp_raw) - 1
                    spclen_oversampled = (
                        spclen * analysisparameters["resamplefactor"] + 1
                    )
                    disp_amp_os = resample(disp_amp_raw, spclen_oversampled)
                    disp_freq_os = np.linspace(0, channel.fs / 2, spclen_oversampled)

                    disp_amp_os = disp_amp_os[100:]
                    disp_freq_os = disp_freq_os[100:]

                    max_disp_freq_os = disp_freq_os[np.argmax(disp_amp_os)]

                    max_disp_amp_os = disp_amp_os[np.argmax(disp_amp_os)]
                    f_ampl_os = max_disp_amp_os - 3

                    # Interpolate FAS to find frequency at which FAS is -3dB of peak amplitude on both sides of peak frequency
                    f1_os = interpolate.interp1d(
                        disp_amp_os[disp_freq_os < max_disp_freq_os],
                        disp_freq_os[disp_freq_os < max_disp_freq_os],
                        fill_value="extrapolate",
                    )(f_ampl_os)

                    f2_os = interpolate.interp1d(
                        disp_amp_os[disp_freq_os > max_disp_freq_os],
                        disp_freq_os[disp_freq_os > max_disp_freq_os],
                        fill_value="extrapolate",
                    )(f_ampl_os)

                    # Compute damping ratio
                    damping_ratio_os = (
                        (abs(f2_os - f1_os)) / (2 * max_disp_freq_os)
                    ) * 100

                    #################################################
                    # Smoothed  Damping  ############################
                    #################################################
                    disp_amp = disp_amp[10:]
                    disp_freq = disp_freq[10:]

                    disp_amp = spectrumSmoothingWindow(disp_amp, 5)  # Emaar
                    # disp_amp = spectrumSmoothingWindow(disp_amp, 11) # Yalova

                    if analysisparameters["modaldispresample"] == True:
                        # if True == True:
                        spclen = len(disp_amp) - 1
                        spclen_oversampled = (
                            spclen * analysisparameters["resamplefactor"] + 1
                        )
                        disp_amp = resample(disp_amp, spclen_oversampled)
                        disp_freq = np.linspace(0, channel.fs / 2, spclen_oversampled)

                    max_disp_freq = disp_freq[np.argmax(disp_amp)]

                    max_disp_amp = disp_amp[np.argmax(disp_amp)]
                    f_ampl = max_disp_amp - 3

                    # Interpolate FAS to find frequency at which FAS is -3dB of peak amplitude on both sides of peak frequency
                    f1 = interpolate.interp1d(
                        disp_amp[disp_freq < max_disp_freq],
                        disp_freq[disp_freq < max_disp_freq],
                        fill_value="extrapolate",
                    )(f_ampl)

                    f2 = interpolate.interp1d(
                        disp_amp[disp_freq > max_disp_freq],
                        disp_freq[disp_freq > max_disp_freq],
                        fill_value="extrapolate",
                    )(f_ampl)

                    # Compute damping ratio
                    damping_ratio = ((abs(f2 - f1)) / (2 * max_disp_freq)) * 100
                    modal_damping[indices[mi]] = round(
                        damping_ratio, 3
                    )  # Insert into array

                    modal_freqs[indices[mi]] = round(max_disp_freq, 3)

                    #################################################
                    # Damping Comparison ############################
                    # Plotting ######################################
                    #################################################

                    fig, ax = plt.subplots(1, figsize=(16, 9))
                    plt.subplots_adjust(
                        top=0.94, bottom=0.05, right=0.98, left=0.07
                    )  # Adjust the value as needed

                    imax = np.argmax(disp_amp)
                    imax_os = np.argmax(disp_amp_os)
                    fmax, amax = disp_freq[imax], disp_amp[imax]
                    fmax_os, amax_os = disp_freq_os[imax_os], disp_amp_os[imax_os]

                    ax.plot(
                        disp_freq,
                        disp_amp,
                        lw=1.5,
                        color="red",
                        label=f"Smoothed\nDamping: {round(damping_ratio, 3)}%\nFn: {round(float(fmax), 3)}Hz\nF1: {round(float(f1), 3)} - F2: {round(float(f2), 3)}",
                    )  # "#d62728"
                    ax.plot(
                        disp_freq_os,
                        disp_amp_os,
                        lw=1.5,
                        color="blue",
                        label=f"Raw Oversampled\nDamping: {round(damping_ratio_os, 3)}%\nFn: {round(float(fmax_os), 3)}Hz\nF1: {round(float(f1_os), 3)} - F2: {round(float(f2_os), 3)}",
                    )  # "#d62728"

                    ax.scatter(
                        fmax, amax, facecolors="none", edgecolors="red", alpha=0.8
                    )
                    ax.scatter(
                        f1, amax - 3, facecolors="none", edgecolors="red", alpha=0.8
                    )
                    ax.scatter(
                        f2, amax - 3, facecolors="none", edgecolors="red", alpha=0.8
                    )

                    ax.scatter(
                        fmax_os,
                        amax_os,
                        facecolors="none",
                        edgecolors="blue",
                        alpha=0.8,
                    )
                    ax.scatter(
                        f1_os,
                        amax_os - 3,
                        facecolors="none",
                        edgecolors="blue",
                        alpha=0.8,
                    )
                    ax.scatter(
                        f2_os,
                        amax_os - 3,
                        facecolors="none",
                        edgecolors="blue",
                        alpha=0.8,
                    )

                    ax.axhline(amax, color="red", ls="--", alpha=0.4)
                    ax.axhline(amax - 3, color="red", ls="--", alpha=0.4)

                    ax.axhline(amax_os, color="blue", ls="--", alpha=0.4)
                    ax.axhline(amax_os - 3, color="blue", ls="--", alpha=0.4)

                    # Plot grid properties
                    ax.grid(alpha=0.50, linestyle="--", lw=0.5)
                    ax.tick_params(axis="both", labelsize=11)
                    ax.minorticks_on()

                    # Plot legend
                    ax.legend(loc="upper right", prop={"size": 11})

                    # Set labels
                    ax.set_xlabel("Frequency (Hz)", fontsize=11)
                    ax.set_ylabel("Amplitude", fontsize=11)

                    # Set limits
                    ax.set_xlim(f1 - 0.3, f2 + 0.3)
                    ax.set_ylim(max_disp_amp - 18, max_disp_amp + 10)

                    plt.savefig(
                        f"datasheet/damping/figs/{filename}_damp_{indices[mi]}.png",
                        dpi=int(300),
                    )

                    #################################################
                    #################################################
                    #################################################

                #################################################
                # Append channel data to df_time_series dataframe

                channel_df = pd.DataFrame({f"{channel.chano}": [channel]})
                channels_df = pd.concat([channel_df, channels_df], axis=1)

                # print(modal_acc_arr)

                #################################################

        # print(modal_damping)
        # print(modal_freqs)
        ######################################
        # Correcting - Checking Integrity of the Data
        ######################################
        # Corrects direction of the channel
        # channels_df = channelDirectionCorrection(channels_df)

        # Swaps the channels (Due to misplacements or incorrect naming)
        # channels_df = channelDirectionSwap(channels_df)

        #################################################
        # Modal Accelerations and Modal Displacements
        #################################################

        # Create arrays for modal accelerations and displacements

        uniq_direction = list(set(channelparameters["mainchannel_direction"]))
        uniq_chacode = list(set(channelparameters["mainchannel_code"]))

        # mode_num = len(channelparameters["mode"])
        # modal_acc_arr = np.empty(mode_num, dtype=object)
        # modal_disp_arr = np.empty(mode_num, dtype=object)
        # modal_shape = np.zeros(mode_num)
        # modal_damping = np.zeros(mode_num)

        ######################################
        # Generate Figures
        ######################################

        # Simple geometry of the building (Building Model)
        # plotSimpleGeometry(buildingparameters, channelparameters)

    ######################################
    analysisfinish = process_time()
    print(f"Analysis Finished!!! - {filename} - {analysisfinish - analysisstart}sec")
    ######################################

    return modal_freqs, modal_damping


# Run Function
# filepath = "records"
# filename = "Acc_TB-20231224_210000.tdms"

# autoFieldAnalyzer(filepath, filename)


"""
    #################################################
    # Modal Accelerations and Modal Displacements
    #################################################
    
    # Create arrays for modal accelerations and displacements
    modal_acc_arr = np.empty(mode_num, dtype=object)
    modal_disp_arr = np.empty(mode_num, dtype=object)
    modal_shape = np.zeros(mode_num)
    modal_damping = np.zeros(mode_num)
    
    for mode in range(mode_num):
        f = channel.freq_bp[mode_filter.mode_index.values[mode]]
        
        lowcut_m = mode_filter.lowcut.values[mode]
        highcut_m = mode_filter.highcut.values[mode]
        order_m = mode_filter.order.values[mode]
        
        b, a = butter(order_m, [lowcut_m/(fn), highcut_m/(fn)], btype="bandpass")
        modal_acc = filtfilt(b, a, channel.data_bp, method="gust")
        modal_acc = filtfilt(b, a, modal_acc, method="gust")
        modal_acc = filtfilt(b, a, modal_acc, method="gust")
        
        modal_acc_arr[mode] = modal_acc

        # Integrate to displacement (Integrate - Baseline corrrection - bandpass)
        modal_vel = cumtrapz(modal_acc, dx= channel.delta, initial=0)
        modal_vel = modal_vel - np.mean(modal_vel)
        
        # 0.1Hz - 10Hz order:3 defaulth for integration filtering
        b, a = butter(3, [0.1/(fn), 10/(fn)], btype="bandpass")
        modal_vel = filtfilt(b, a, modal_vel, method="gust")

        modal_disp = cumtrapz(modal_vel, dx= channel.delta, initial=0)
        modal_disp = modal_disp - np.mean(modal_disp)
        
        b, a = butter(3, [0.1/(fn), 10/(fn)], btype="bandpass")
        modal_disp = filtfilt(b, a, modal_disp, method="gust") * 9810

        modal_disp_arr[mode] = modal_disp
        
        
        # Mode Shapes
        modal_peak_ind = mode_filter.modal_peak.values[mode]

        if mode_shape_synch == True:
            #ms_sych_array[mode]
            peakd = modal_disp[int(modal_peak_ind+ms_sych_array[cha_count])]

        elif mode_shape_synch == False:
            peakd = modal_disp[modal_peak_ind]
        
        modal_shape[mode] = peakd
        
        
        #################################################
        # Damping Ratio
        #################################################
        if channel.chano == "0":
            
            # Damping Ratio
            #################################################
            # Spectrum Properties
            wlen = 120      # as second (segment uzunluğu bulunan sönümü çok hassas etkiliyor!)
            overlap = 2     # 2 = %50, 3 = %33 and so on  

            # Calculate FAS of modal displacements 
            disp_freq, disp_amp = welchMethod(modal_disp, wlen, overlap, channel.fs, "SD")

            max_disp_freq = disp_freq[np.argmax(disp_amp)]
            max_disp_amp = disp_amp[np.argmax(disp_amp)]
            f_ampl = max_disp_amp - 3

            # Interpolate FAS to find frequency at which FAS is -3dB of peak amplitude on both sides of peak frequency
            f1 = interpolate.interp1d(  disp_amp[disp_freq < max_disp_freq], 
                                        disp_freq[disp_freq < max_disp_freq], 
                                        fill_value="extrapolate")(f_ampl)

            f2 = interpolate.interp1d(  disp_amp[disp_freq > max_disp_freq], 
                                        disp_freq[disp_freq > max_disp_freq], 
                                        fill_value="extrapolate")(f_ampl)
           
            # Compute damping ratio
            damping_ratio = ((abs(f2 - f1)) / (2 * max_disp_freq))*100
            modal_damping[mode] = damping_ratio         # Insert into array 

        #################################################

    channel.modal_acc = modal_acc_arr
    channel.modal_disp = modal_disp_arr
    channel.modal_shape = modal_shape
    channel.modal_damping = modal_damping

    


    # Read tdms file
    #try:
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
                    if ~filtered_channel_names['Channels'].isin([channeltdms.name]).any():
                        continue 
                
                # Create Channel class
                channel = Channel(channeltdms)


                ######################################       
                # Append channel directions to list
                cha_directions.append(channel.direction)
                        
                # Baseline correction
                if params.baseline_state == True:
                    channel.data = baselineCorrection(channel.data, params.baseline_type, params.baseline_order)
                    # Filter
                    if params.filter_state == True:
                        channel.data = filterRecord(channel.data, params.filter_type, params.filter_highcut, params.filter_lowcut, channel.fs, params.filter_order)
                        
                elif params.baseline_state == False:
                    # Filter
                    if params.filter_state == True: 
                        channel.data = filterRecord(channel.data, params.filter_type, params.filter_highcut, params.filter_lowcut, channel.fs, params.filter_order)
                
                channel.unit_string = "g" # Tanımlanan unit_string yanlış, ivmeölçer cihaza degree yazılmış       
                correction_factor, unit = accUnitCorrection(channel.unit_string, params.acc_unit)

                channel.unit_string = unit
                channel.data = channel.data * correction_factor

                ######################################

                ######################################
                # Acceleration-Displacement Data 

                # Velocity and Displacement Integration
                channel.data_vel = TD_integration(channel.data*9.81, channel.delta, True, params)
                channel.data_disp = TD_integration(channel.data_vel, channel.delta, True, params)
                
                # Spectral Density
                channel.freq, channel.amp = welchMethod(channel.data, params.spectrumwindowlenght, params.spectrumoverlap, channel.fs, params.spectrumscale)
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
        #mapping(params)

        # Acceleration and Displacement Time Series
        #plotAccDisp(channels_df, params)

        # Power Spectral Density from basement and top floor
        #plotBaseTopPSD(channels_df, params)

        # Horizontal Acceleration Response Spectrums with DD1-DD2-DD3-DD2 Design Spectrums
        #plotResponseSpectrum(channels_df, params)

        # Seismic Isolator Relative Displacements
        #plotBottomTopIsolator(channels_df, params, True)

        # Ground Motion Arias Intensity Levels and Significant Durations
        #plotArias(channels_df, params)
        ######################################
        
        ######################################
        analysisfinish = process_time()
        print(f"Analysis Finished!!! - {filename} - {analysisfinish-analysisstart}sec")
        ######################################

    else:
        pass
    #except Exception as e:
        # Handle the exception
    #    print(f"Failed to execute file {filename}")
    #    print(f"Error type: {type(e).__name__}")
    #    print(f"Error message: {str(e)}")
"""

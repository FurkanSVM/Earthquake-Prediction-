from functions.frequency_domain import spectrogramFunction


def baselineCorrection(data, method, order=3):
    """
    Returns detrended time series
    - Inputs:
        data : Data to be detrended (array)
        method : Detrending method (line, polyline, avarage) (string)
        order: Order of the polynomial (int)
    - Outputs:
        Detrended data (array)
    """
    from numpy import array, mean
    from obspy.signal.detrend import simple, polynomial

    if method == "line":
        detrended = simple(array(data))
        return detrended
    elif method == "polynomial":
        detrended = polynomial(array(data), order=order)
        return detrended
    elif method == "average":
        detrended = data - mean(data)
        return detrended
    else:
        raise ValueError("Baseline Correction type error!")


def overSample(data, fs, fs_new):
    """
    Resampling function for oversampling of the time series
    - Inputs
        data: data array (1d array)
        fs: Current samping rate (float)
        fs_new: Resampled signal sampling rate(float)
    - Outputs
        data_rs: Resampled data (1d array)
        time: time array (1d array)
    """
    from scipy.signal import resample
    from numpy import linspace

    npts_pre = len(data)
    npts_post = int(npts_pre * (fs_new / fs))

    data_rs = resample(data, npts_post)
    time = linspace(0, npts_post / fs_new, npts_post, endpoint=False)

    return data_rs, time


def filterRecord(data, btype, highcut, lowcut, fs, order):
    """
    Returns filtered time series
    - Inputs:
        data : Data to be filtered (array)
        btype : Filter Type as string (bandpass, lowpass, highpass) (str)
        highcut: Highpass filter cutoff frequency (float)
        lowcut : Lowpass filter cutoff frequency (float)
        fs : Sampling rate (float)
        order : Filter order (int)
    - Outputs:
        Filtered data (1D array)
    """
    from scipy.signal import filtfilt

    b, a = butterworthFilter(btype, highcut, lowcut, fs, order=order)
    w, h = getFrequencyResponse(a, b, fs)
    return filtfilt(b, a, data, method="gust")


def butterworthFilter(btype, highcut, lowcut, fs, order):
    """
    - Inputs:
        btype : Filter Type as string (bandpass, lowpass, highpass)
        highcut: Highpass filter cutoff frequency
        lowcut : Lowpass filter cutoff frequency
        fs : Sampling rate
        order : Filter order
    - Outputs:
        IIR filter nominator(a) and denominator(b)
    """
    from scipy.signal import butter

    fn = 0.5 * fs
    if btype == "bandpass":
        b, a = butter(order, [highcut / fn, lowcut / fn], btype=btype)
    elif btype == "lowpass":
        b, a = butter(order, lowcut / fn, btype=btype)
    elif btype == "highpass":
        b, a = butter(order, highcut / fn, btype=btype)
    else:
        raise ValueError("Filter type error!")

    return b, a


def getFrequencyResponse(a, b, fs):
    """
    - Inputs
        a: IIR filter a nominator
        b: IIR filter b denominator
        fs: sampling rate
    - Outputs
        Frequency response of the designed filter
    """
    from scipy.signal import freqz
    from numpy import pi, log10

    w, h = freqz(a, b, worN=8192)
    return w * fs / (2 * pi), -20 * log10(abs(h))


def removePLNoise(channel, params):
    """
    Removal of Irregular Pulse-Like Noises From an Acceleration Time Series.
    Algorithm compares amplitudes estimated from periodogram.
    Compares avarage amplitudes between 20-100Hz with 55-65Hz.
    When the mean amplitude between 55Hz-65Hz surpasses a curtain level compared to 20Hz-100Hz level,
    algorithm removes the relevant window(time segment).
    - Inputs
        data: acceleration data
        params or channel: Channel class parameters
        window_length: Segment duration as second default 1 second
        ....
    - Outputs
        data_f: Acceleration time series data with the removed noise
        t_f: Acceleration time series time domain with the removed noise
    """
    from numpy import mean, delete, concatenate, arange
    #    from scipy.signal import spectrogram

    # Spectrogram parameters
    fs = channel.fs  # Sampling rate
    window_length = params.nperseg  # Time window lenght as second
    nperseg = int(fs * window_length)
    noverlap = nperseg / 2

    data = channel.data
    t = channel.t
    npts = channel.npts
    fx_res = fs / nperseg
    fx_len = int((fs / fx_res) / 2 + 1)
    tx_res = noverlap / fs
    tx_len = int((npts / fs) / tx_res - 1)

    # Time domain residual
    dw = tx_res / 2
    dw_len = int(dw * fs - 1)

    # Parameters
    f_deflow = 30  # Hz
    f_defhigh = 98
    f_tarlow = 52  # Hz
    f_tarhigh = 68  # Hz
    trigger_ratio = params.plnoisefactor

    # Indexes
    ind_deflow = int(f_deflow / fx_res)
    ind_defhigh = int(f_defhigh / fx_res)
    ind_tarlow = int(f_tarlow / fx_res)
    ind_tarhigh = int(f_tarhigh / fx_res)

    # Calculate Spectrogram
    fx, tx, Sxx = spectrogramFunction(data, fs, nperseg, noverlap)

    # Take the transpose of Spectrogram amplitude matrix [fx x tx]
    Sxx = Sxx.T

    removal_list = []
    for t_seg in range(tx_len):
        x = mean(Sxx[t_seg][ind_deflow:ind_defhigh])
        y = mean(Sxx[t_seg][ind_tarlow:ind_tarhigh])
        noise_ratio = y / x
        # ratio_list.append(noise_ratio)

        if noise_ratio > trigger_ratio:
            start_ind = int((tx[t_seg] - (tx_res / 2)) * fs)
            end_ind = int((tx[t_seg] + (tx_res / 2)) * fs)
            removal_list.append(arange(start_ind, end_ind + 1))

    if not removal_list:
        pass

    else:
        # Delete noisy segments
        data_f = delete(data, concatenate(removal_list))[dw_len:-dw_len]
        t_f = delete(t, concatenate(removal_list))[dw_len:-dw_len]

    return data_f, t_f


def removePLNoisev2(channel, params):
    """
    Removal of Irregular Pulse-Like Noises from an Acceleration Time Series.
    Algorithm compares amplitudes estimated from periodogram.
    Compares avarage amplitudes between 0-2Hz over all data with the time window's avarage between 0-2Hz
    When the mean amplitude between 0-2Hz surpasses a curtain level compared to time window's avarage level,
    algorithm removes the relevant window (time segment).
    - Inputs
        channel: channel parameter class
        params: parameter class
    - Outputs
        data_filtered: acceleration data with the removed noise
        t_filtered: time domain with removed noise
    """
    from numpy import mean, delete, concatenate, arange, zeros

    # Spectrogram parameters
    fs = channel.fs  # Sampling rate
    seg_sec = params.nperseg  # Segment lenght as second
    nperseg = int(fs * seg_sec)  # Number of data points in segment
    noverlap = nperseg / 2

    data = channel.data
    npts = channel.npts
    fx_res = fs / nperseg
    fx_len = int((fs / fx_res) / 2 + 1)
    tx_res = noverlap / fs
    tx_len = int((npts / fs) / tx_res - 1)

    # Time domain residual
    dw = tx_res / 2
    dw_len = int(dw * fs - 1)

    # Parameters
    f_deflow = 0  # Hz
    f_defhigh = 1.5  # Hz
    trigger_ratio = params.plnoisefactor

    # Parameter indexes
    ind_deflow = int(f_deflow / fx_res)
    ind_defhigh = int(f_defhigh / fx_res)

    # Calculate Spectrogram
    fx, tx, Sxx = spectrogramFunction(data, fs, nperseg, noverlap)

    # Take the transpose of Spectrogram amplitude matrix [fx * tx]
    Sxx = Sxx.T

    control_array = zeros(tx_len)
    for i in range(tx_len):
        control_array[i] = mean(Sxx[i][ind_deflow:ind_defhigh])
    control_mean = mean(control_array)

    ratio_mean, noisedata = [], []
    trigger, trigger2 = 0, 0
    for t_seg in range(tx_len):
        tseg_mean = mean(Sxx[t_seg][ind_deflow:ind_defhigh])
        ratio_mean.append(tseg_mean)

        if tseg_mean > control_mean * trigger_ratio:
            start_ind = int((tx[t_seg] - (tx_res / 2)) * fs)
            end_ind = int((tx[t_seg] + (tx_res / 2)) * fs)
            noisedata.append(arange(start_ind, end_ind + 1))

            if trigger == 0:
                start_ind = int((tx[t_seg - 1] - (tx_res / 2)) * fs)
                end_ind = int((tx[t_seg - 1] + (tx_res / 2)) * fs)
                noisedata.append(arange(start_ind, end_ind + 1))

            trigger = 1

        elif tseg_mean <= control_mean and trigger == 1:
            start_ind = int((tx[t_seg] - (tx_res / 2)) * fs)
            end_ind = int((tx[t_seg] + (tx_res / 2)) * fs)
            noisedata.append(arange(start_ind, end_ind + 1))

            trigger = 0
            trigger2 = 1

        elif tseg_mean <= control_mean and trigger2 == 1:
            start_ind = int((tx[t_seg] - (tx_res / 2)) * fs)
            end_ind = int((tx[t_seg] + (tx_res / 2)) * fs)
            noisedata.append(arange(start_ind, end_ind + 1))

            trigger = 0
            trigger2 = 0

        else:
            trigger = 0

    # If noise data is empty abort file
    if len(noisedata) >= 2:
        # Delete noisy segments
        data_filtered = delete(data, concatenate(noisedata))[dw_len:-dw_len]
        t_filtered = arange(0, len(data_filtered)) / fs

        return data_filtered, t_filtered


def channelDirectionCorrection(channels_df):
    """
    Change the direction of the channel
    - Inputs
        channels_df: Dataframe containing channel classes
    - Outputs
        channels_df: Updated dataframe containing channel classes
    """
    import pandas as pd

    path = "inputs/"
    filename_direction_correction = "channel-direction-correction.txt"

    direction_cha_array = pd.read_csv(
        f"{path}{filename_direction_correction}", sep=",", header=None
    )

    cor_num = direction_cha_array.shape[0]

    for corr_ind in range(cor_num):
        columns_to_correct = [
            str(col) for col in direction_cha_array.iloc[corr_ind].to_list()
        ]

        channels_df[columns_to_correct[0]][0].data = (
            channels_df[columns_to_correct[0]][0].data * -1
        )
        channels_df[columns_to_correct[0]][0].data_vel = (
            channels_df[columns_to_correct[0]][0].data_vel * -1
        )
        channels_df[columns_to_correct[0]][0].data_disp = (
            channels_df[columns_to_correct[0]][0].data_disp * -1
        )

    return channels_df


def channelDirectionSwap(channels_df):
    """
    Swaps the channels of misplaced sensors
    e.g. 32,36 in the text file means, swapping data of the channel 32 with channel 36
    - Inputs
        channels_df: Dataframe containing channel classes
    - Outputs
        channels_df: Updated dataframe containing channel classes
    """
    import pandas as pd

    path = "inputs/"
    filename_swap = "channel-swap.txt"
    filename_direction_correction = "channel-direction-correction.txt"

    swap_cha_array = pd.read_csv(f"{path}{filename_swap}", sep=",", header=None)

    swap_num = swap_cha_array.shape[0]

    for swap_ind in range(swap_num):
        columns_to_swap = [str(col) for col in swap_cha_array.iloc[swap_ind].to_list()]

        # This line of code swaps columns but we just need to change the data
        # channels_df[columns_to_swap] = channels_df[columns_to_swap[::-1]]

        ###########

        data0 = channels_df[columns_to_swap[0]][0].data
        data1 = channels_df[columns_to_swap[1]][0].data
        channels_df[columns_to_swap[0]][0].data = data1
        channels_df[columns_to_swap[1]][0].data = data0

        data0 = channels_df[columns_to_swap[0]][0].data_vel
        data1 = channels_df[columns_to_swap[1]][0].data_vel
        channels_df[columns_to_swap[0]][0].data_vel = data1
        channels_df[columns_to_swap[1]][0].data_vel = data0

        data0 = channels_df[columns_to_swap[0]][0].data_disp
        data1 = channels_df[columns_to_swap[1]][0].data_disp
        channels_df[columns_to_swap[0]][0].data_disp = data1
        channels_df[columns_to_swap[1]][0].data_disp = data0

        data0 = channels_df[columns_to_swap[0]][0].amp
        data1 = channels_df[columns_to_swap[1]][0].amp
        channels_df[columns_to_swap[0]][0].amp = data1
        channels_df[columns_to_swap[1]][0].amp = data0

        data0 = channels_df[columns_to_swap[0]][0].freq
        data1 = channels_df[columns_to_swap[1]][0].freq
        channels_df[columns_to_swap[0]][0].freq = data1
        channels_df[columns_to_swap[1]][0].freq = data0

    return channels_df

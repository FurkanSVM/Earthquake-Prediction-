def fourierAmplitude(data, delta, npts):
    """
    Returns the Fourier spectrum of the time series
    - Inputs:
        data : Aceleration time-series data (1d array)
        delta: Time step (float)
        npts : Number of data points in acceleration array (int)
    - Outputs:
        freq : Frequency (1d array)
        amp : Fourier Amplitude (1d array)
    """
    from numpy.fft import rfft
    from numpy import linspace

    amp = abs(rfft(data))
    freq = linspace(0, int((1 / delta) / 2), int((npts / 2) + 1))

    return freq, amp


def welchMethod(data, window_length, overlap, fs, scaletype):
    """
    Returns the Power Spectral Density with Welch's Method averaging
    - Inputs:
        data: Aceleration time-series
        window_length : Length of each segment
        overlap : Number of points to overlap between segments
        fs : Sampling rate
        type : Power spectral density or spectral density
    - Outputs:
        f: Frequency (array)
        a: Amplitude (array)
    """

    from scipy.signal import welch, windows
    from numpy import sqrt, log10

    window_size = int(window_length * fs)
    window = windows.hann(window_size)
    freq, amp = welch(
        data, fs=fs, window=window, nperseg=window_size, noverlap=window_size // overlap
    )  # window_size/overlap

    if scaletype == "SD":
        return freq, 20 * log10(sqrt(amp))

    if scaletype == "PSD":
        return freq, 10 * log10(amp)


def spectrumSmoothingWindow(amp_data, points):
    from scipy.signal.windows import triang
    from numpy import mean, sum, copy

    if points < 2 or points > 15:
        raise ValueError(f"Number {points} is out of the allowed range (2 to 15).")

    if points % 2 == 0:
        points = points + 1

    edge = int((points - 1) / 2)
    npts = len(amp_data)
    window = triang(points)
    sum_window = sum(window)

    amp_data_sm = copy(amp_data)
    for i in range(edge, npts - edge):
        seg_ind_start = i - edge
        seg_ind_end = i + edge + 1
        data_seg = amp_data[seg_ind_start:seg_ind_end] * window
        amp_data_sm[i] = sum(data_seg) / sum_window

    return amp_data_sm


def crossSpectralDensity(data, fs, window_duration):
    """
    Estimate the cross power spectral density, Pxy, using Welch’s method. Calculate Singular Values.
    In SVD, the lines represent the principal components of the data.
    The first line represents the direction of maximum variance in the data,
    the second line represents the direction of the second highest variance,
    and so on. The singular values represent the amount of variance explained by each principal component.
    - Inputs
        data: Dataframe containing time series data (channels x number of data points) E.g. 12x36000
        fs: Sampling rate (int)
        window_duration: Window(segment) length as second (int)
    - Outputs
        singular_values: 3D-matrix containing SVD Lines (3D array)
        freq: Frequency domain as 1D-array  (array)
        fres: Frequency resolution as Hz (float)
        ncha: Number of channels (int)
    """
    from scipy import signal
    import numpy as np

    # Drop NaN rows - this also makes the column sizes equal
    data = data.dropna()

    # Parameters
    ncha = data.shape[1]
    npts = data.shape[0]
    columns = data.columns
    for column in columns:
        _, _, direction = column.split("_")
        direction = str(direction[0])

    window_length = int(window_duration * fs)
    window = signal.windows.hann(window_length)

    # Convert to Numpy array
    data_fdd = data.values

    # Calculating Auto Cross-Spectral Density
    freq, PSD_matrix = signal.csd(
        data_fdd.T.reshape(ncha, 1, npts),
        data_fdd.T.reshape(1, ncha, npts),
        fs=fs,
        nperseg=window_length,
        noverlap=window_length / 2,
        window=window,
    )

    # Convert PSD_matrix to float64
    # PSD_matrix = PSD_matrix

    nwin = PSD_matrix.shape[2]
    fres = freq[1] - freq[0]

    # Initialized the matrix where the Singular Values were saved
    singular_values = np.zeros((ncha, ncha, nwin))

    # Initialized the matrix where the Singular Vectors were saved
    singular_vectors = np.zeros((ncha, ncha, nwin), dtype=complex)

    # Loop through singular values
    for _i in range(np.shape(PSD_matrix)[2]):
        U1, S1, _V1_t = np.linalg.svd(PSD_matrix[:, :, _i])
        U1_1 = np.transpose(U1)
        S1 = np.diag(S1)
        S1rad = np.sqrt(S1)
        singular_values[:, :, _i] = S1rad
        singular_vectors[:, :, _i] = U1_1

    return singular_values, freq, fres, ncha


def spectrogramFunction(data, fs, nperseg, noverlap):
    """
    Returns the Spectrogram of the time series
    - Inputs
        data : aceleration time-series data
        fs : sampling rate
        nperseg : segment length
        noverlap : segment overlap
    - Outputs
        fx : Array of sample frequencies.
        tx : Array of segment times.
        Sxx: Spectrogram of x. By default, the last axis of Sxx corresponds to the segment times.
    """
    from scipy import signal

    noverlap = nperseg / 2

    w = signal.blackman(nperseg)
    fx, tx, Sxx = signal.spectrogram(
        data * 1_000_000, fs, nperseg=nperseg, noverlap=noverlap, scaling="density"
    )

    return fx, tx, Sxx


def peakPicking(data, fs, params):
    """
    Peak picking algorithm to find local maximas
    - Inputs
        data: amplitude data (array)
        fs: sampling rate (int)
        params: parameter class
    - Outputs
        peak indexes as array
    """
    from numpy import zeros, mean, array
    from scipy.signal import find_peaks

    numpeaks = params.numpeaks
    interest_start = params.intereststart
    interest_end = params.interestend
    hdist = params.horizontaldistance
    promfactor = params.prominancefactor

    peak_ind = zeros(numpeaks)

    fres = (fs / 2) / (len(data) - 1)
    interest_s = round((interest_start * (1 / fres - 1)) + 1)
    interest_e = round((interest_end * (1 / fres - 1)) + 1)

    data_interest = data[interest_s:interest_e]
    distind = hdist * round(1 / fres)
    promfactor = mean(data_interest) * promfactor

    peaks, _ = find_peaks(data_interest, distance=distind, prominence=promfactor)

    if len(peaks) < numpeaks:
        numpeaks = len(peaks)

    if len(peaks) == 0:
        for j in range(numpeaks):
            peak_ind[j] = 0
    else:
        for j in range(numpeaks):
            peak_ind[j] = peaks[j] + interest_s

    return array(peak_ind).astype(int)


def peakPickingSemi(data, freq, semifreqs, fres, fs, params):
    """
    Peak picking algorithm to find local maximas
    - Inputs
        data: spectrum amplitude data
        fs: sampling rate
        .....

    - Outputs
        peak amplitude and frequency values
    """
    import numpy as np

    # Index values
    ind_freqs = np.divide(semifreqs, fres).astype(int)
    ind_freqs = ind_freqs.values[0]
    neighbour_ind = int((1 / fres) * params.semiautorange)

    # Range of indexes to look for peaks
    ind_freqs_range = []
    for ind in ind_freqs:
        # print(ind)
        ind_freqs_range.append([ind - neighbour_ind, ind + neighbour_ind])

    a_max_list, f_max_list = [], []
    for m in range(semifreqs.shape[1]):
        a_max = max(data[ind_freqs_range[m][0] : ind_freqs_range[m][1]])
        f_max = freq[
            np.argmax(data[ind_freqs_range[m][0] : ind_freqs_range[m][1]])
            + ind_freqs_range[m][0]
        ]
        a_max_list.append(a_max)
        f_max_list.append(f_max)

    return a_max_list, f_max_list


def computeAandB(xi, w, dt):
    """
    Response Spectrum, Calculation of A and B matrices
    - Inputs
        xi: critical damping ratio
        w: angular frequencies
        dt: time step
    - Outputs:
        Matrices A and B
    """

    from numpy import sqrt, exp, sin, cos, array

    # Reduce the terms since all is matrix multiplication.
    xi2 = xi * xi  # D2
    w2 = w**2  # W2
    one_ov_w2 = 1.0 / w2  # A7
    sqrt_b2 = sqrt(1.0 - xi2)
    w_sqrt_b2 = w * sqrt_b2  # A1

    exp_b = exp(-xi * w * dt)  # A0
    two_b_ov_w2 = (2 * xi**2 - 1) / (w**2 * dt)
    two_b_ov_w3 = 2 * xi / (w**3 * dt)

    sin_wsqrt = sin(w_sqrt_b2 * dt)  # A2
    cos_wsqrt = cos(w_sqrt_b2 * dt)  # A3

    # A matrix
    a_11 = exp_b * (xi / sqrt_b2 * sin_wsqrt + cos_wsqrt)  # Eq 2.7d(1)
    a_12 = exp_b / (w * sqrt_b2) * sin_wsqrt  # Eq 2.7d(2)
    a_21 = -w / sqrt_b2 * exp_b * sin_wsqrt  # Eq 2.7d(3)
    a_22 = exp_b * (cos_wsqrt - xi / sqrt_b2 * sin_wsqrt)  # Eq 2.7d(4)

    a = array([[a_11, a_12], [a_21, a_22]])

    # B matrix
    bsqrd_ov_w2_p_xi_ov_w = two_b_ov_w2 + xi / w
    sin_ov_wsqrt = sin_wsqrt / w_sqrt_b2
    xwcos = xi * w * cos_wsqrt
    wsqrtsin = w_sqrt_b2 * sin_wsqrt

    # Eq 2.7e
    b_11 = (
        exp_b
        * (bsqrd_ov_w2_p_xi_ov_w * sin_ov_wsqrt + (two_b_ov_w3 + one_ov_w2) * cos_wsqrt)
        - two_b_ov_w3
    )
    b_12 = (
        -exp_b * (two_b_ov_w2 * sin_ov_wsqrt + two_b_ov_w3 * cos_wsqrt)
        - one_ov_w2
        + two_b_ov_w3
    )
    b_21 = (
        exp_b
        * (
            bsqrd_ov_w2_p_xi_ov_w * (cos_wsqrt - xi / sqrt_b2 * sin_wsqrt)
            - (two_b_ov_w3 + one_ov_w2) * (wsqrtsin + xwcos)
        )
        + one_ov_w2 / dt
    )
    b_22 = (
        -exp_b
        * (
            two_b_ov_w2 * (cos_wsqrt - xi / sqrt_b2 * sin_wsqrt)
            - two_b_ov_w3 * (wsqrtsin + xwcos)
        )
        - one_ov_w2 / dt
    )

    b = array([[b_11, b_12], [b_21, b_22]])

    return a, b


def responseNigamJennings(acc, dt, periods, xi):
    """
    Implementation of the response spectrum calculation from Nigam and Jennings (1968).

    Ref: Nigam, N. C., Jennings, P. C. (1968) Digital calculation of response spectra from strong-motion earthquake
    records. National Science Foundation.
    https://authors.library.caltech.edu/records/qnb4w-n7g42

    - Inputs
        acc: acceleration in g (float array)
        periods: response periods of interest (float array)
        dt: time step of the acceleration time series (float)
        xi: critical damping factor (float)
    - Outputs
        Response acceleration , response velocity, response displacement (float array)
    """
    from numpy import array, zeros, zeros_like, newaxis

    acc = -array(acc, dtype=float)
    periods = array(periods, dtype=float)
    if periods[0] == 0:
        s = 1
    else:
        s = 0
    w = 6.2831853 / periods[s:]

    dt = float(dt)
    xi = float(xi)

    # implement: delta_t should be less than period / 20

    a, b = computeAandB(xi, w, dt)

    resp_u = zeros([len(periods), len(acc)], dtype=float)
    resp_v = zeros([len(periods), len(acc)], dtype=float)

    for i in range(len(acc) - 1):  # possibly speed up using scipy.signal.lfilter
        # x_i+1 = A cross (u, v) + B cross (acc_i, acc_i+1)  # Eq 2.7a
        resp_u[s:, i + 1] = (
            a[0][0] * resp_u[s:, i]
            + a[0][1] * resp_v[s:, i]
            + b[0][0] * acc[i]
            + b[0][1] * acc[i + 1]
        )
        resp_v[s:, i + 1] = (
            a[1][0] * resp_u[s:, i]
            + a[1][1] * resp_v[s:, i]
            + b[1][0] * acc[i]
            + b[1][1] * acc[i + 1]
        )

    w2 = w**2
    if s:
        sdof_acc = zeros_like(resp_u, dtype=float)
        sdof_acc[s:] = (
            -2 * xi * w[:, newaxis] * resp_v[s:] - w2[:, newaxis] * resp_u[s:]
        )
        sdof_acc[0] = acc
    else:
        sdof_acc = -2 * xi * w[:, newaxis] * resp_v[s:] - w2[:, newaxis] * resp_u[s:]

    return sdof_acc, resp_v, resp_u


def absmax(a, axis=None):
    """
    Returns absolute maximum value
    """
    from numpy import where

    amax = a.max(axis)
    amin = a.min(axis)

    return abs(where(-amin > amax, amin, amax))


def pseudoResponseSpectra(motion, dt, periods, xi):
    """
    Computes the maximum response displacement, pseudo velocity and pseudo acceleration.

    - Inputs
        motion: Acceleration in g (float array)
        dt: The time step (float)
        periods: The period of SDOF oscilator (float array)
        xi: Fraction of critical damping (e.g. 0.05) (float)
    - Output
        Spectral displacement, pseudo spectral velocity, pseudo spectral acceleration (float array)
    """
    from numpy import array, ones_like, where, pi

    periods = array(periods, dtype=float)
    if periods[0] == 0:
        s = 1
        w = ones_like(periods)
        w[1:] = 2 * pi / periods[1:]
    else:
        s = 0
        w = 2 * pi / periods
    resp_a, resp_v, resp_u = responseNigamJennings(motion, dt, periods, xi)

    sds = absmax(resp_u, axis=1)
    svs = w * sds
    sas = w**2 * sds
    sas = where(periods < dt * 6, absmax(motion), sas)

    return sas, svs * 9.81, sds * 9.81 * 100


def responseTimeSeries(motion, dt, periods, xi):
    """
    Computes the elastic response to the acceleration time series
    - Inputs
        motion: Acceleration in g (float array)
        dt: The time step (float)
        periods: The period of SDOF oscillator (float array)
        xi: Fraction of critical damping (e.g. 0.05) (float)
    - Outputs
        Response displacements, response velocities, response accelerations (float array)
    """

    response_acc, response_vel, response_disp = responseNigamJennings(
        motion, dt, periods, xi
    )

    return response_acc[0], response_vel[0] * 9.81, response_disp[0] * 9.81 * 100


def horizontalAccDesignSpectrum(Sds, Sd1, T):
    """
    Calculation of Horizontal Acceleration Desing Spectrum
    (Yatay Elastik Ivme Tasarim Spektrumu Hesabi)
    - Inputs
        Sds: Short period design spectrum acceleration factor (float)
            (Kisa periyot tasarim spektral ivme katsayisi)
        Sd1: Design spectrum acceleration factor for 1 second period (float)
            (1.0 saniye periyot için tasarim spektral ivme katsayisi)
        T: Periods to calculate design spectrum (float Array)
    - Outputs
        designspectrum: Horizontal Design Spectrum (float Array)
    """

    from numpy import zeros

    TA = 0.2 * Sd1 / Sds
    TB = Sd1 / Sds
    TL = 6
    npts = len(T)
    designspectrum = zeros(npts)

    for i in range(len(T)):
        if T[i] < TA:
            designspectrum[i] = (0.4 + 0.6 * (T[i] / TA)) * Sds
        elif T[i] >= TA and T[i] <= TB:
            designspectrum[i] = Sds
        elif T[i] > TB and T[i] <= TL:
            designspectrum[i] = Sd1 / T[i]
        elif T[i] > TL:
            designspectrum[i] = Sd1 * TL / (T[i] ** 2)

    return designspectrum


def verticalAccDesignSpectrum(Sds, Sd1, T):
    """
    Calculation of Vertical Acceleration Desing Spectrum
    (Dusey Elastik Ivme Tasarim Spektrumu Hesabi)
    - Inputs
        Sds: Short period design spectrum acceleration factor (float)
            (Kisa periyot tasarim spektral ivme katsayisi)
        Sd1: Design spectrum acceleration factor for 1 second period (float)
            (1.0 saniye periyot için tasarim spektral ivme katsayisi)
        T: Periods to calculate design spectrum (float Array)
    - Outputs
        designspectrum: Vertical Design Spectrum (float Array)
    """

    from numpy import zeros

    TA = 0.2 * Sd1 / Sds
    TB = Sd1 / Sds
    TL = 6
    TAD, TBD, TLD = TA / 3, TB / 3, TL / 2

    npts = len(T)
    designspectrum = zeros(npts)

    for i in range(len(T)):
        if T[i] < TAD:
            designspectrum[i] = (0.32 + 0.48 * (T[i] / TAD)) * Sds
        elif T[i] >= TAD and T[i] <= TBD:
            designspectrum[i] = 0.8 * Sds
        elif T[i] > TBD:
            designspectrum[i] = 0.8 * Sds * TBD / T[i]

    return designspectrum


def horizontalDispDesignSpectrum(Sds, Sd1, T):
    """
    Calculation of Horizontal Displacement Desing Spectrum
    (Yatay Elastik Deplasman Tasarim Spektrumu Hesabi)
    - Inputs
        Sds: Short period design spectrum acceleration factor (float)
            (Kisa periyot tasarim spektral ivme katsayisi)
        Sd1: Design spectrum acceleration factor for 1 second period (float)
            (1.0 saniye periyot için tasarim spektral ivme katsayisi)
        T: Periods to calculate design spectrum (float Array)
    - Outputs
        designspectrum: Horizontal Design Spectrum (float Array)
    """
    from numpy import zeros

    TA = 0.2 * Sd1 / Sds
    TB = Sd1 / Sds
    TL = 6
    npts = len(T)
    designspectrum = zeros(npts)

    for i in range(len(T)):
        if T[i] < TA:
            val = (0.4 + 0.6 * (T[i] / TA)) * Sds
        elif T[i] >= TA and T[i] <= TB:
            val = Sds
        elif T[i] > TB and T[i] <= TL:
            val = Sd1 / T[i]
        elif T[i] > TL:
            val = Sd1 * TL / (T[i] ** 2)

        designspectrum[i] = (T[i] ** 2) / (4 * (3.14) ** 2) * (9.81) * val

    return designspectrum

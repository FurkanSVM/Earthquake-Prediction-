import numpy as np
from scipy.interpolate import interp1d


def CalculateSds(Ss, soiltype):
    """
    Calculation spectral short period constant
    - Inputs
        Ss: Ss constant(float)
        soiltype: Soil type according to TBDY2018 (e.g. "ZA", "ZD") (string)
    - Outputs
        Sds: Short period design spectrum acceleration factor (float)
            (Kisa periyot tasarim spektral ivme katsayisi)
    """
    Ss_range = [0.25, 0.50, 0.75, 1.00, 1.25, 1.50]
    FS_table = {
        "ZA": [0.8, 0.8, 0.8, 0.8, 0.8, 0.8],
        "ZB": [0.9, 0.9, 0.9, 0.9, 0.9, 0.9],
        "ZC": [1.3, 1.3, 1.2, 1.2, 1.2, 1.2],
        "ZD": [1.6, 1.4, 1.2, 1.1, 1.0, 1.0],
        "ZE": [2.4, 1.7, 1.3, 1.1, 0.9, 0.8],
    }

    if Ss < Ss_range[0]:
        FS_row = np.polyfit(Ss_range[0:2], list(FS_table[soiltype])[0:2], 1)
        FS_constant = np.poly1d(FS_row)
        Fs = float(format(FS_constant(Ss), ".2f"))
        Sds = Ss * Fs

    elif Ss > Ss_range[-1]:
        FS_row = np.polyfit(Ss_range[-3:-1], list(FS_table[soiltype])[-3:-1], 1)
        FS_constant = np.poly1d(FS_row)
        Fs = float(format(FS_constant(Ss), ".2f"))
        Sds = Ss * Fs

    else:
        FS_row = interp1d(Ss_range, FS_table[soiltype], kind="linear")
        FS_constant = FS_row(Ss)
        Fs = round(float(FS_constant), 2)
        Sds = Ss * Fs

    return Sds


def CalculateSd1(S1, soiltype):
    """
    Calculation spectral 1 second period constant
    - Inputs
        S1: S1 constant(float)
        soiltype: Soil type according to TBDY2018 (e.g. "ZA", "ZD") (string)
    - Outputs
        Sd1: Design spectrum acceleration factor for 1 second period (float)
            (1.0 saniye periyot için tasarim spektral ivme katsayisi)
    """
    S1_range = [0.10, 0.20, 0.30, 0.40, 0.50, 0.60]
    F1_table = {
        "ZA": [0.8, 0.8, 0.8, 0.8, 0.8, 0.8],
        "ZB": [0.8, 0.8, 0.8, 0.8, 0.8, 0.8],
        "ZC": [1.5, 1.5, 1.5, 1.5, 1.5, 1.4],
        "ZD": [2.4, 2.2, 2.0, 1.9, 1.8, 1.7],
        "ZE": [4.2, 3.3, 2.8, 2.4, 2.2, 2.0],
    }

    if S1 < S1_range[0]:
        F1_row = np.polyfit(S1_range[0:2], list(F1_table[soiltype])[0:2], 1)
        F1_factor = np.poly1d(F1_row)
        F1 = float(format(F1_factor(S1), ".2f"))
        Sd1 = S1 * F1

    elif S1 > S1_range[-1]:
        F1_row = np.polyfit(S1_range[-3:-1], list(F1_table[soiltype])[-3:-1], 1)
        F1_factor = np.poly1d(F1_row)
        F1 = float(format(F1_factor(S1), ".2f"))
        Sd1 = S1 * F1

    else:
        F1_row = interp1d(S1_range, F1_table[soiltype], kind="linear")
        F1_factor = F1_row(S1)
        F1 = round(float(F1_factor), 2)
        Sd1 = S1 * F1

    return Sd1


def Vs30toSoiltype(vs30):
    """
    - Input
        vs30: Time-averaged shear-wave velocity (Vs) to a depth of 30 meters
    - Output
        soiltype: Soil type according to TBDY2018
    """
    if vs30 == 0:
        # If station has no vs30 value set, use this vs30 value as default
        vs30 = 500  # ZC as default

    if vs30 > 1500:
        soiltype = "ZA"
    elif 760 < vs30 <= 1500:
        soiltype = "ZB"
    elif 360 < vs30 <= 760:
        soiltype = "ZC"
    elif 180 < vs30 <= 360:
        soiltype = "ZD"
    elif vs30 <= 180:
        soiltype = "ZE"

    return soiltype

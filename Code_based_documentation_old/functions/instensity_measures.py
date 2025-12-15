from functions.filter import *


def TD_integration(input_array, delta, corr_status, params):
    """
    Time domain integration of time series Acc>Vel - Vel>Disp
    - Inputs
        input_array : acceleration or velocity array object
        delta : sampling interval (float)
        corr_status : baseline correection status (boolean)
        order : baseline correction order (int)
    - Outputs
        output_array : Velocity or displacement array

    """
    # from obspy.signal.detrend import spline
    from scipy.integrate import cumtrapz

    if corr_status == True:
        # output_array = spline(cumtrapz(input_array, dx= delta, initial=0), order=order, dspline=len(input_array))
        output_array = filterRecord(
            cumtrapz(input_array, dx=delta, initial=0),
            params.filter_type,
            params.filter_highcut,
            params.filter_lowcut,
            int(1 / delta),
            params.filter_order,
        )

    elif corr_status == False:
        output_array = cumtrapz(input_array, dx=delta, initial=0)

    return output_array


def TD_integration2(input_array, delta, corr_status, analysisparameters):
    """
    Time domain integration of time series Acc>Vel - Vel>Disp
    - Inputs
        input_array : acceleration or velocity array object
        delta : sampling interval (float)
        corr_status : baseline correection status (boolean)
        order : baseline correction order (int)
        analysisparameters: analysis parameters (JSON data)
    - Outputs
        output_array : Velocity or displacement array

    """
    # from obspy.signal.detrend import spline
    from scipy.integrate import cumtrapz

    if corr_status == True:
        # output_array = spline(cumtrapz(input_array, dx= delta, initial=0), order=order, dspline=len(input_array))
        output_array = filterRecord(
            cumtrapz(input_array, dx=delta, initial=0),
            analysisparameters["filtertype"],
            analysisparameters["highcut"],
            analysisparameters["lowcut"],
            int(1 / delta),
            analysisparameters["order"],
        )

    elif corr_status == False:
        output_array = cumtrapz(input_array, dx=delta, initial=0)

    return output_array


def ariasIntensity(
    data, delta, time, start_level=int(5), end_level=int(95), dec=int(2)
):
    """
    Calculate Arias Intensity
    - Inputs
        data : acceleration data of the record (m/s**2) (array)
        delta : time interval between each sample (float)
        time : record's time domain (array)
        start_level : min arias percentage level for duration (int)
        end_level : max arias percentage level for duration (int)
        dec : decimation number (int)
    - Outputs
        arias : arias intensity peak (float)
        aritime : arias intensity values as m/s (array)
        significant_end : Significant duration end point index value (int)
        significant_start : Significant duration start point index value (int)
        significant_duration : Significant Duration Td (Duration between start-end arias intensity level) (float)
    """
    from numpy import where, trapz, sqrt, insert
    from scipy.integrate import cumtrapz

    ncoef = 3.1416 / (2 * 9.81)
    acc = data * sqrt(ncoef)
    aritime = cumtrapz(acc**2) * delta
    arias = trapz(acc**2) * delta

    significant_start = where(aritime >= start_level / 100 * arias)[0][0]
    significant_end = where(aritime >= end_level / 100 * arias)[0][0]

    significant_duration = time[significant_end] - time[significant_start]

    aritime = insert(aritime, 0, 0.0)

    return (
        round(arias, dec),
        aritime,
        significant_end,
        significant_start,
        round(significant_duration, dec),
    )


def cumulativeAbsoluteVelocity(data, delta, unit, dec):
    """
    -CAV Calculation Function
    -https://www.caee.ca/10CCEEpdf/2010EQConf-000046.pdf
    - Inputs
        data : acceleration data of the record (array)
        delta : time interval between each sample (float)
        unit: unit of acceleration (str)
        dec : decimation number (int)

    ### cavtype : Select cav to be calculated "cav" or "scav" (string) ---cancelled

    - Outputs
        cav : classic cav value (float)
        cavtime : classic cav time domain (array)
        scav : standardized cav value (float)
        scavtime : standardized cav time domain (array)
    """
    from numpy import trapz, abs, floor, ceil, max, zeros, append, full
    from scipy.integrate import cumtrapz
    from unit_correction import scavunit

    if unit == "Raw":  # Count
        # Classic CAV
        cav = trapz(abs(data)) * delta
        cavtime = cumtrapz(abs(data)) * delta
        cavtime = append(cavtime, [cavtime[-1]])

        scav = None
        scavtime = None

        return round(cav, dec), cavtime, scav, scavtime

    else:
        # Classic CAV
        cav = trapz(abs(data)) * delta
        cavtime = cumtrapz(abs(data)) * delta
        cavtime = append(cavtime, [cavtime[-1]])

        # Standardized CAV
        t0 = 1.0  # 1 s window
        nw = int(floor(len(data) * delta / t0))  # number of windows
        ns = int(ceil(t0 / delta))  # npts in each time window

        scav = 0
        scavtime = zeros(int(nw * ns))
        for ii in range(1, nw):
            imin = int((ii - 1) * ns + 1)
            imax = int(ii * ns + 1)
            if imax < len(data):
                maxw = max(abs(data[imin:imax]))
                # threshold level is accepted as 0.025g
                if maxw >= scavunit(unit):
                    scav = scav + trapz(abs(data[imin:imax])) * delta
                    scavtime[imin:imax] = scav

                else:
                    scav = scav
                    scavtime[imin:imax] = scav

                    # lendiff = len(cavtime) - len(scavtime)
                    # scavtime = append(scavtime, full(lendiff, fill_value=10))

        lendiff = len(cavtime) - len(scavtime)
        if lendiff == 0:
            pass
        else:
            scavtime[-int(1 / delta) :] = full(int(1 / delta), fill_value=scav)
            scavtime = append(scavtime, full(lendiff, fill_value=scav))

        return round(cav, dec), cavtime, round(scav, dec), scavtime


def calculateMMI(data_acc, data_vel):
    """
    - Inputs
        data_acc: acceleration data array cm/s2
        data_vel: velocity data array cm/s
    - Outputs
        mmi: mmi intensity (float)
    """
    from numpy import log10

    mmi_array = []
    for ind in range(len(data_acc)):
        mmi_array.append((11 / 7) * log10(abs(data_acc[ind] * data_vel[ind])) + 4.27)

    mmi = max(mmi_array)

    return round(mmi, 2)

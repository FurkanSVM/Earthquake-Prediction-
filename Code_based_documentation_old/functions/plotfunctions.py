import matplotlib.pyplot as plt

from functions.parameters import *
from functions.unit_correction import *
from functions.frequency_domain import *
from classes.Params import *

# Read plot parameters file
plotparams = PlotParams()


def setcolors(lendata):
    if lendata <= 10:
        colors = plt.cm.tab10(range(lendata))
    elif lendata <= 20:
        colors = plt.cm.tab20(range(lendata))
    else:
        raise Exception("Not enough distinct colors")
    return colors


def plotAcc(channel, params, directory_path):
    """
    Function to generate Acceleration time series for each channel seperately
    - Inputs:
        channel: Channel Class
        params: input file parameter Class
        directory_path: path for to save plot
    - Outputs:
        Saves the figure in the selected directory
    """
    fig, ax = plt.subplots(
        1,
        figsize=(float(plotparams.figsizex), float(plotparams.figsizey)),
        gridspec_kw={"hspace": 0},
    )
    fig.suptitle(
        f"Acceleration Time Series  Channel: {channel.name} Startttime: {channel.start_datetime}",
        fontsize=float(plotparams.titlefsize),
    )
    colors = setcolors(1)

    cha_pga = float(round(abs(max(channel.data, key=abs)), 5))
    ax.plot(
        channel.t,
        channel.data,
        label=f"{channel.name} PGA: {cha_pga}{channel.unit_string}",
        color=colors,
        lw=float(plotparams.linewidth),
    )

    ax.grid(alpha=0.25, linestyle="--")
    ax.tick_params(axis="both", labelsize=float(plotparams.labelfsize))
    ax.minorticks_on()
    ax.legend(prop={"size": float(plotparams.legendfsize)})

    ax.set_ylabel(
        f"Acceleration [{channel.unit_string}]", fontsize=float(plotparams.labelfsize)
    )
    ax.set_xlabel("Time [s]", fontsize=float(plotparams.labelfsize))

    plt.savefig(
        f"{directory_path}/{channel.direction}/{channel.sensor_id}_{channel.formatted_start_datetime}_Acc_TS.png",
        dpi=int(plotparams.dpi),
    )
    plt.close(fig)


def plotAllTS(sta_header, sta_data, plotparams):
    # Station Parameters
    net_code = str(sta_header["netcode"].values[0])
    sta_code = str(sta_header["stacode"].values[0])
    sta_province = str(sta_header["staprovince"][0])
    sta_district = str(sta_header["stadistrict"][0])
    sta_loc = f"{str(sta_province)}/{str(sta_district)}"
    repi = round(float(sta_header["repi"].values[0]), 2)

    fig, ax = plt.subplots(
        3,
        sharex=True,
        sharey=False,
        figsize=(float(plotparams["figsizex"]), float(plotparams["figsizey"])),
        gridspec_kw={"hspace": 0},
    )

    fig.suptitle(
        f"Acceleration Time Series\nNetwork: {net_code}  Station: {sta_code} Location: {sta_loc}  Repi: {repi}km",
        fontsize=float(plotparams["titlefsize"]),
    )

    colors = setcolors(len(sta_data))

    for cha_no in range(len(sta_data)):
        cha_code = str(sta_data.iloc[cha_no]["chacode"])
        cha_data = sta_data.iloc[cha_no]["data"]
        cha_time = sta_data.iloc[cha_no]["timesec"]
        cha_unit = str(sta_data.iloc[cha_no]["unit"])

        cha_pga = round(abs(max(cha_data, key=abs)), 2)

        ax[cha_no].plot(
            cha_time,
            cha_data,
            label=f"{cha_code} (PGA: {cha_pga} {cha_unit})",
            color=colors[cha_no],
            lw=float(plotparams["linewidth"]),
        )

        ax[cha_no].grid(alpha=0.25, linestyle="--")
        ax[cha_no].tick_params(axis="both", labelsize=float(plotparams["labelfsize"]))
        ax[cha_no].minorticks_on()
        ax[cha_no].legend(prop={"size": float(plotparams["legendfsize"])})

    ax[1].set_ylabel(
        f"Acceleration [{cha_unit}]", fontsize=float(plotparams["labelfsize"])
    )
    ax[2].set_xlabel("Time [s]", fontsize=float(plotparams["labelfsize"]))

    plt.savefig(
        f"outputs/figures/2_Time_Series_Acc/{sta_code}_Time_Series_Acc.png",
        dpi=int(plotparams["dpi"]),
    )
    plt.close(fig)


def plotSpectralDensity(freq, amp, channel, params, directory_path, peak_ind=None):
    """
    Function to generate Acceleration time series for each channel seperately
    - Inputs:
        freq :
        amp :
        channel
        params
        directory_path:
        peak_ind
    - Outputs:
        Saves the figure in the selected directory
    """

    if params.spectrumscale == "PSD":
        plotparams.spectrumtitle = "Power Spectral Density"
        plotparams.spectrumunit = r"${{mg}^2}/{Hz}$"

    elif params.spectrumscale == "SD":
        plotparams.spectrumtitle = "Power Spectral Density"
        plotparams.spectrumunit = r"${{mg}^2}/{Hz}$"

    else:
        raise ValueError("Spectrumscale type error!")

    fig, ax = plt.subplots(
        1,
        figsize=(float(plotparams.figsizex), float(plotparams.figsizey)),
        gridspec_kw={"hspace": 0},
    )

    fig.suptitle(
        f"{plotparams.spectrumtitle}  Channel: {channel.name} Startttime: {channel.start_datetime}",
        fontsize=float(plotparams.titlefsize),
    )

    colors = setcolors(1)

    ax.plot(
        freq, amp, label=f"{channel.name}", color=colors, lw=float(plotparams.linewidth)
    )

    if params.autopeakpicking == True:
        # Plot hollow circles for peaks
        for i in range(params.numpeaks):
            f = freq[peak_ind[i]]
            a = amp[peak_ind[i]]
            ax.scatter(
                f,
                a,
                s=20,
                facecolors="none",
                edgecolors="r",
                label=f"Mode {i + 1}: {round(f, 3)} Hz",
            )

    ax.set_xscale(plotparams.spectrumxscale)
    ax.set_yscale(plotparams.spectrumyscale)
    ax.set_xlim(0, plotparams.spectrumxlim)
    # ax.set_ylim(0.0001, 0.02)

    ax.grid(alpha=0.25, linestyle="--")
    ax.tick_params(axis="both", labelsize=float(plotparams.labelfsize))
    ax.minorticks_on()
    ax.legend(prop={"size": float(plotparams.legendfsize)})

    ax.set_ylabel(
        f"{plotparams.spectrumtitle} [{plotparams.spectrumunit}]",
        fontsize=float(plotparams.labelfsize),
    )
    ax.set_xlabel("Frequency [Hz]", fontsize=float(plotparams.labelfsize))

    plt.savefig(
        f"{directory_path}/{channel.direction}/{channel.name}_{channel.formatted_start_datetime}_Spectrum.png",
        dpi=int(plotparams.dpi),
    )
    plt.close(fig)


def plotSpectrogram(channel, params, directory_path):
    """
    Function to generate Spectrogram for each channel seperately
    - Inputs:
        channel: Channel Class
        params: input file parameter Class
        directory_path: path for to save plot
    - Outputs:
        Saves the figure in the selected directory
    """
    import matplotlib.colors as colors

    fig, ax = plt.subplots(
        1,
        figsize=(float(plotparams.figsizex), float(plotparams.figsizey)),
        gridspec_kw={"hspace": 0},
    )
    fig.suptitle(
        f"Spectrogram  Channel: {channel.name} Startttime: {channel.start_datetime}",
        fontsize=float(plotparams.titlefsize),
    )

    vmin, vmax = 10000, 1000000000
    nperseg = int(params.nperseg * channel.fs)
    noverlap = nperseg / 2
    fx, tx, Sxx = spectrogramFunction(channel.data, channel.fs, nperseg, noverlap)

    mappable = ax.pcolormesh(
        tx, fx, Sxx, norm=colors.LogNorm(vmin=vmin, vmax=vmax)
    )  # , shading="auto", antialiased=True)
    ax.set_xlabel("Time [s]", fontsize=float(plotparams.labelfsize))
    ax.set_ylabel("Frequency [Hz]", fontsize=float(plotparams.labelfsize))

    clb = plt.colorbar(mappable, orientation="vertical", anchor=(0.1, 0.9), aspect=70)
    clb.set_label(r"Spectral Density")

    plt.savefig(
        f"{directory_path}/{channel.direction}/{channel.sensor_id}_{channel.formatted_start_datetime}_Acc_SPCT.png",
        dpi=int(plotparams.dpi),
    )
    plt.close(fig)


def plotSingularValues(
    singular_values,
    freq,
    fres,
    ncha,
    columns,
    channel,
    cha_dir,
    peak_ind,
    params,
    directory_path,
    file_freq_path,
):
    from numpy import log10

    alpha_start = 0.30  # Transparancy

    # Plot singular values (log scale)
    fig, ax = plt.subplots(1, 1, sharey=True, sharex="col", figsize=(8, 5))
    ax.set_title(
        f"Singular Values Plot - {cha_dir} Direction - (Resolution: {round(fres, 3)}Hz)"
    )

    for i in range(ncha):
        if i == 0:
            # ax.plot(freq, singular_values[i, i],  color="cornflowerblue",
            ax.plot(
                freq,
                10 * log10(singular_values[i, i]),
                color="cornflowerblue",
                # label= f"{columns[i]}",
                lw=float(plotparams.linewidth) * 1.2,
            )
            # ax.plot(freq, 10*log10(singular_values[i, i]), color=colors[i], label= f"{columns[i]}", lw= float(plotparams.linewidth)/2 )
        else:
            # ax.plot(freq, singular_values[i, i], color="black",
            ax.plot(
                freq,
                10 * log10(singular_values[i, i]),
                color="black",
                # label= f"{columns[i]}",
                lw=float(plotparams.linewidth) * 0.75,
                alpha=alpha_start * (0.88**i),
            )

    # Plot local maxima points for modal frequencies
    if params.autopeakpicking == True:
        # Plot hollow circles for peaks
        for j in range(params.numpeaks):
            f = freq[peak_ind[j]]
            a = singular_values[0, 0][peak_ind[j]]
            ax.scatter(
                f,
                10 * log10(a),
                s=20,
                facecolors="none",
                edgecolors="r",
                label=f"Mode {j + 1}: {round(f, 3)} Hz",
            )

    ax.grid(alpha=0.25, linestyle="--")
    ax.tick_params(axis="both", labelsize=10)
    ax.minorticks_on()

    ax.set_xscale("log")
    # ax.set_yscale("log")
    ax.set_xlim(0.2, 10)
    ax.set_ylim(-48, 0)

    # ax.set_xscale(plotparams.spectrumxscale)
    # ax.set_yscale(plotparams.spectrumyscale)
    # ax.set_xlim(0, plotparams.spectrumxlim)

    ax.set_xticks([0.2, 0.3, 0.4, 0.5, 1, 1.5, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    ax.set_xticklabels([0.2, 0.3, 0.4, 0.5, 1, 1.5, 2, 3, 4, 5, 6, 7, 8, 9, 10])

    ax.set_xlabel("Frequency [Hz]", fontsize=11)
    ax.set_ylabel(r"dB  $[mg^2/Hz]$", fontsize=11)

    ax.legend(prop={"size": float(plotparams.legendfsize)})
    plt.savefig(
        f"{directory_path}/{cha_dir}/{channel.formatted_start_datetime}_SVD.png",
        dpi=int(plotparams.dpi),
    )
    plt.close(fig)

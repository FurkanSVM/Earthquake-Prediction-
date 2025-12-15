import os
import warnings

import matplotlib.pyplot as plt
import pandas as pd

from functions.parameters import *
from functions.unit_correction import *
from functions.frequency_domain import *
from functions.instensity_measures import *

from classes.Params import *

# Read plot parameters file
plotparams = PlotParams()

direction_str = ["X", "Y", "Z"]
blok_str = ["A1", "A2", "C"]


# Function to get different color codes for different data (lines)
def setcolors(lendata):
    if lendata <= 10:
        colors = plt.cm.tab10(range(lendata))
    elif lendata <= 20:
        colors = plt.cm.tab20(range(lendata))
    else:
        raise Exception("Not enough distinct colors")
    return colors


# Function to format tick labels
def round_formatter(x, pos):
    return f"{x:.2f}"  # Format to two decimal places


def coorPolarity(x, y):
    """
    Degree and radius calculator for the polarity plot
    """
    from numpy import sqrt
    from math import atan2
    from numpy import zeros

    npts = min(len(x), len(y))
    rad = zeros(npts)
    deg = zeros(npts)

    for i in range(npts):
        rad[i] = sqrt((x[i] ** 2) + (y[i] ** 2))
        deg[i] = atan2(y[i], x[i])  # /math.pi*180

    return deg, rad


def mapping(params):
    import folium
    from folium import Choropleth
    from folium import PolyLine
    from geopy.distance import geodesic

    # Create a folium.Map object
    m = folium.Map(location=[params.latitude, params.longitude], zoom_start=10)
    # tiles='Stamen Toner', attr='Stamen')
    # folium.TileLayer('cartodbpositron').add_to(m)
    # folium.TileLayer('stamenterrain').add_to(m)

    # Add choropleth layer for the outline with GeoJSON data and customized line properties
    Choropleth(
        geo_data="inputs/mtadirifay_2012.geojson",
        fill_opacity=0.9,  # Set fill color to transparent for the outline
        line_opacity=0.9,  # Adjust line opacity for the outline
        line_weight=4.5,  # Adjust line thickness for the outline
        line_color="yellow",  # Change line color to yellow for the outline
    ).add_to(m)

    # Add choropleth layer using GeoJSON data
    Choropleth(
        geo_data="inputs/mtadirifay_2012.geojson",
        fill_opacity=0.95,
        line_opacity=0.95,
        line_weight=3,  # Adjust line thickness
        line_color="red",
    ).add_to(m)

    # Add earthquake marker with a different icon
    folium.Marker(
        location=[params.eq_latitude, params.eq_longitude],
        icon=folium.Icon(color="red", icon="exclamation-triangle", prefix="fa"),
    ).add_to(m)

    # Add building marker with a different icon
    folium.Marker(
        location=[params.latitude, params.longitude],
        icon=folium.Icon(color="blue", icon="building", prefix="fa"),
    ).add_to(m)

    # Draw a line between the markers
    line = PolyLine(
        locations=[
            [params.eq_latitude, params.eq_longitude],
            [params.latitude, params.longitude],
        ],
        color="green",
        weight=3,
        opacity=0.8,
    ).add_to(m)

    # Calculate distance between the markers in kilometers
    distance_km = geodesic(
        (params.eq_latitude, params.eq_longitude), (params.latitude, params.longitude)
    ).kilometers

    # Display distance as a popup on the line
    line.add_child(folium.Popup(f"Uzaklık: {distance_km:.2f} kilometre"))

    """
    # Calculate midpoint between the markers
    midpoint = [(params.eq_latitude + params.latitude) / 2, (params.eq_longitude + params.longitude) / 2]

    # Add a marker at the midpoint with the distance as a label
    distance_marker = Marker(
        location=midpoint,
        icon=None,  # No need for an icon at the midpoint
        popup=f"Distance: {distance_km:.2f} kilometers",
        tooltip=f"Distance: {distance_km:.2f} kilometers",  # Alternatively, you can use a tooltip
    ).add_to(m)
    """
    # Save the map to an HTML file
    m.save(outfile="outputs/figures/map.html")


def plotAccDisp(channels, params):
    """
    Function to generate Acceleration and Displacement time series
    - Inputs:
        channel: Channel Class
        params: input file parameter Class
    - Outputs:
        Saves the figures
    """

    # Specify the directory path
    figure_path_acc_time = "outputs/figures/acceleration-displacement"
    # Create the directory
    if not os.path.exists(f"{figure_path_acc_time}"):
        os.makedirs(f"{figure_path_acc_time}", exist_ok=True)

    path = "inputs/"
    filename = "plt-acc-disp.txt"

    acc_disp_array = read_csv(f"{path}{filename}", sep=",", header=None)
    nblok = acc_disp_array.shape[0]

    # Loop for the different bloks e.g. A1, A2, C
    for i in range(nblok):
        ib = acc_disp_array.iloc[i].dropna().astype(int).values  # chano
        subplot_num = int(len(direction_str) * 2)

        # Create figure
        fig, ax = plt.subplots(
            subplot_num,
            figsize=(float(plotparams.figsizex), float(plotparams.figsizey)),
            gridspec_kw={"hspace": 0},
            sharex=False,
            sharey=False,
        )
        fig.suptitle(
            f"İvme-Deplasman Zaman Serileri - Blok:{blok_str[i]}",
            fontsize=float(plotparams.titlefsize),
        )

        # Adjust the space between the plot title and the figure
        plt.subplots_adjust(
            top=0.95, bottom=0.05, right=0.95, left=0.05
        )  # Adjust the value as needed

        colors = setcolors(len(ib))

        # Loop for acceleration and displacement plots
        for ad in range(2):
            # Loop for the different directions
            for d in range(len(direction_str)):
                d = d + ad * (len(direction_str))
                # print(d)

                # Loop for the different channels
                for c in range(len(ib)):
                    # Dataframe index no as a string
                    dfi = str(ib[c])

                    # Define the current channel class
                    channel = channels[dfi][0]
                    if ad == 0:
                        data = channel.data
                        # PGA of the channel
                        cha_pga = float(round(abs(max(data, key=abs)), 2))
                        data_label = f"Kanal: {channel.chano} - Max: {cha_pga}{channel.unit_string}"
                        mmi = calculateMMI(channel.data / 0.9806, channel.data_vel / 10)
                        legend_title = f"İvme - {channel.direction} Yönü - MMI: {mmi}"
                        # Set offset for the plot
                        if c == 0:
                            acc_plot_offset = cha_pga * 1.25

                    elif ad == 1:
                        data = channel.data_disp
                        # PGA of the channel
                        cha_pgd = float(round(abs(max(data, key=abs)), 2))
                        data_label = f"Kanal: {channel.chano} - Max: {cha_pgd} mm"
                        legend_title = f"{channel.direction} Yönü - Deplasman"
                        if c == 0:
                            acc_plot_offset = cha_pgd * 1.25

                    ax[d].plot(
                        channel.t_datetime,
                        data - (c * acc_plot_offset),
                        label=data_label,
                        color=colors[c],
                        lw=float(plotparams.linewidth),
                    )

                # Plot grid properties
                ax[d].grid(alpha=0.50, linestyle="--", axis="x")
                ax[d].tick_params(axis="both", labelsize=float(plotparams.labelfsize))
                ax[d].minorticks_on()

                # Remove vertical axis labels
                ax[d].set_yticklabels([])

                # Plot legend
                ax[d].legend(
                    title=legend_title,
                    loc="upper right",
                    prop={"size": float(plotparams.legendfsize)},
                )

                # Increase the number in channel array to plot for direction
                ib = ib + 1

            ib = ib - len(direction_str)

        # Plot axis labels
        ax[1].set_ylabel(
            f"İvme [{channel.unit_string}]", fontsize=float(plotparams.labelfsize)
        )
        ax[4].set_ylabel(f"Deplasman [mm]", fontsize=float(plotparams.labelfsize))
        ax[-1].set_xlabel("Zaman", fontsize=float(plotparams.labelfsize))

        # Remove y-axis labels on the subplot located on the right (axs[0, 2] and axs[1, 2])
        ax[0].set_xticklabels([])
        ax[1].set_xticklabels([])
        ax[2].set_xticklabels([])
        ax[3].set_xticklabels([])
        ax[4].set_xticklabels([])

        plt.savefig(
            f"{figure_path_acc_time}/Acc_Disp_{blok_str[i]}.png",
            dpi=int(plotparams.dpi),
        )
        plt.close(fig)


def plotBaseTopPSD(channels, params):
    """
    Function to estimate Power Spectral Densities of basement and top floor time series
    - Inputs:
        channel: Channel Class
        params: input file parameter Class
    - Outputs:
        Saves the figures
    """
    from matplotlib.ticker import FuncFormatter

    # Specify the directory path
    figure_path_acc_time = "outputs/figures/base-top-psd"
    # Create the directory
    if not os.path.exists(f"{figure_path_acc_time}"):
        os.makedirs(f"{figure_path_acc_time}", exist_ok=True)

    path = "inputs/"
    filename = "plt-base-top-psd.txt"

    base_top_psd_array = read_csv(f"{path}{filename}", sep=",", header=None)
    nblok, ncol = base_top_psd_array.shape

    # Loop for the different bloks e.g. A1, A2, C
    for i in range(nblok):
        ib = base_top_psd_array.iloc[i].dropna().astype(int).values  # chano
        subplot_num = int(len(direction_str))

        # Create figure
        fig, ax = plt.subplots(
            nrows=subplot_num,
            ncols=ncol,
            figsize=(float(plotparams.figsizex), float(plotparams.figsizey)),
            gridspec_kw={"hspace": 0.08, "wspace": 0.18},
            sharex=False,
            sharey=False,
        )
        fig.suptitle(
            f"Zemin-Tepe Güç Spektral Yoğunlukları - Blok:{blok_str[i]}",
            fontsize=float(plotparams.titlefsize),
        )

        # Adjust the space between the plot title and the figure
        plt.subplots_adjust(
            top=0.95, bottom=0.05, right=0.95
        )  # Adjust the value as needed

        colors = setcolors(len(ib))

        # Loop for the different directions (columns)
        for row in range(len(direction_str)):
            # Loop for base and top
            for col in range(ncol):
                # Dataframe index no as a string
                dfi = str(ib[col])

                # Define the current channel class
                channel = channels[dfi][0]

                data_amp = channel.amp
                data_freq = channel.freq

                data_label = f"Kanal: {channel.chano} - {direction_str[row]} Yönü"

                ax[row][col].plot(
                    data_freq,
                    data_amp,
                    label=data_label,
                    color=colors[col],
                    lw=float(plotparams.linewidth) * 2,
                )

                # Limit x axis
                # ax[row][col].set_xlim(0.1, 20)
                ax[row][col].set_xlim(-0.2, 15)

                # Limit y axis
                # ax[row][col].set_ylim(0.00000000001, 0.00001)

                # Set Y axis to log scale
                # ax[row][col].set_yscale("log")

                # Plot grid properties
                ax[row][col].grid(alpha=0.50, linestyle="--")
                ax[row][col].tick_params(
                    axis="both", labelsize=float(plotparams.labelfsize) + 1
                )
                ax[row][col].minorticks_on()

                # Plot legend
                ax[row][col].legend(
                    loc="upper right", prop={"size": float(plotparams.legendfsize) + 2}
                )

            ib = ib + 1

        ib = ib - len(direction_str)

        # Set labels
        ax[1][0].set_ylabel(r"PSD $[mg^2/Hz]$", fontsize=plotparams.labelfsize + 2)
        ax[2][0].set_xlabel("Frekans [Hz]", fontsize=plotparams.labelfsize + 2)
        ax[2][1].set_xlabel("Frekans [Hz]", fontsize=plotparams.labelfsize + 2)

        # Remove y-axis labels on the subplot located on the right (axs[0, 2] and axs[1, 2])
        # ax[0][1].set_yticklabels([])
        # ax[1][1].set_yticklabels([])
        # ax[2][1].set_yticklabels([])

        # Remove x-axis labels on the subplot located on the right (axs[0, 2] and axs[1, 2])
        ax[0][0].set_xticklabels([])
        ax[0][1].set_xticklabels([])
        ax[1][0].set_xticklabels([])
        ax[1][1].set_xticklabels([])

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            # Manually set y axis labels
            ax[0][0].set_yticklabels(ax[0][0].get_yticks())
            ax[1][0].set_yticklabels(ax[1][0].get_yticks())
            ax[2][0].set_yticklabels(ax[2][0].get_yticks())

        # Apply the custom formatter to round tick labels
        ax[0][0].yaxis.set_major_formatter(FuncFormatter(round_formatter))
        ax[1][0].yaxis.set_major_formatter(FuncFormatter(round_formatter))
        ax[2][0].yaxis.set_major_formatter(FuncFormatter(round_formatter))

        plt.savefig(
            f"{figure_path_acc_time}/base-top-psd_{blok_str[i]}.png",
            dpi=int(plotparams.dpi),
        )
        plt.close(fig)


def plotResponseSpectrum(channels, params):
    """
    Function to estimate Power Spectral Densities of basement and top floor time series
    - Inputs:
        channel: Channel Class
        params: input file parameter Class
    - Outputs:
        Saves the figures
    """
    from matplotlib.ticker import FuncFormatter

    # Specify the directory path
    figure_path_resp_spec = "outputs/figures/response-spectrum"
    # Create the directory
    if not os.path.exists(f"{figure_path_resp_spec}"):
        os.makedirs(f"{figure_path_resp_spec}", exist_ok=True)

    path = "inputs/"
    filename = "plt-response-spectrum.txt"

    base_top_psd_array = read_csv(f"{path}{filename}", sep=",", header=None)
    nblok, ncol = base_top_psd_array.shape

    # Create figure
    fig, ax = plt.subplots(
        nrows=nblok,
        ncols=ncol,
        figsize=(float(plotparams.figsizex), float(plotparams.figsizey)),
        gridspec_kw={"hspace": 0.2, "wspace": 0.05},
        sharex=False,
        sharey=True,
    )
    fig.suptitle(f"Yatay İvme Tepki Spektrumu", fontsize=float(plotparams.titlefsize))
    # Adjust the space between the plot title and the figure
    plt.subplots_adjust(top=0.92, bottom=0.05, right=0.95)  # Adjust the value as needed

    colors = setcolors(6)

    # Period array
    period = np.linspace(0, params.respend, int(params.respend / params.respdelta) + 1)

    # Loop for the different bloks e.g. A1, A2, C
    for row in range(nblok):
        ib = base_top_psd_array.iloc[row].dropna().astype(int).values  # chano

        # Loop for the different directions (columns)
        for col in range(ncol):
            # Dataframe index no as a string
            dfi = str(ib[col])

            # Define the current channel class
            channel = channels[dfi][0]

            # Response Spectrum Data
            ######################################

            resp, _, _ = pseudoResponseSpectra(
                channel.data / 1000, params.respdelta, period, params.respdamping
            )

            ax[row][col].set_title(
                f"Blok: {blok_str[row]} - Kanal: {dfi} - {channel.direction} Yönü",
                fontsize=float(plotparams.titlefsize) - 2,
            )

            # Response Spectrum
            ax[row][col].plot(
                period,
                resp,
                label=f"Tepki Spectrumu ",  # MMI: {mmi}
                color=colors[col],
                lw=float(plotparams.linewidth) * 2,
            )

            # DD1 Response Design Spectrum
            # design_dd1 = horizontalAccDesignSpectrum(params.dd1_sds, params.dd1_sd1, period)
            # ax[row][col].plot(period, design_dd1 , label= f"DD1 Tasarım Spectrumu",
            #                color=colors[2], lw = float(plotparams.linewidth), ls="--")

            # DD2 Response Design Spectrum
            # design_dd2 = horizontalAccDesignSpectrum(params.dd2_sds, params.dd2_sd1, period)
            # ax[row][col].plot(period, design_dd2 , label= f"DD2 Tasarım Spectrumu",
            #               color=colors[3], lw = float(plotparams.linewidth), ls="--")

            # DD3 Response Design Spectrum
            design_dd3 = horizontalAccDesignSpectrum(
                params.dd3_sds, params.dd3_sd1, period
            )
            ax[row][col].plot(
                period,
                design_dd3,
                label=f"DD3 Tasarım Spectrumu",
                color=colors[4],
                lw=float(plotparams.linewidth),
                ls="--",
            )

            # DD4 Response Design Spectrum
            design_dd4 = horizontalAccDesignSpectrum(
                params.dd4_sds, params.dd4_sd1, period
            )
            ax[row][col].plot(
                period,
                design_dd4,
                label=f"DD4 Tasarım Spectrumu",
                color=colors[5],
                lw=float(plotparams.linewidth),
                ls="--",
            )

            # Plot grid properties
            ax[row][col].grid(alpha=0.50, linestyle="--")
            ax[row][col].tick_params(
                axis="both", labelsize=float(plotparams.labelfsize) + 1
            )
            ax[row][col].minorticks_on()

            # Plot legend
            ax[row][col].legend(
                loc="upper right", prop={"size": float(plotparams.legendfsize) + 1}
            )

    # Set labels
    ax[1][0].set_ylabel(f"Spektral İvme [g]", fontsize=plotparams.labelfsize + 2)
    ax[2][0].set_xlabel("Periyot [s]", fontsize=plotparams.labelfsize + 2)
    ax[2][1].set_xlabel("Periyot [s]", fontsize=plotparams.labelfsize + 2)

    plt.savefig(
        f"{figure_path_resp_spec}/response-spectrum.png", dpi=int(plotparams.dpi)
    )
    plt.close(fig)


def plotBottomTopIsolator(channels, params, isolator_2d):
    """
    Function to compare Displacement time series of the bottom and top of the seismic isolator
    - Inputs:
        channel: Channel Class
        params: input file parameter Class
    - Outputs:
        Saves the figures
    """

    # Specify the directory path
    figure_path_base_top_isolator = "outputs/figures/bottom-top-isolator"
    # Create the directory
    if not os.path.exists(f"{figure_path_base_top_isolator}"):
        os.makedirs(f"{figure_path_base_top_isolator}", exist_ok=True)

    path = "inputs/"
    filename = "plt-bottom-top-isolator-disp.txt"

    acc_disp_array = read_csv(f"{path}{filename}", sep=",", header=None)
    nblok = acc_disp_array.shape[0]

    # Loop for the different bloks e.g. A1, A2, C
    for i in range(nblok):
        ib = acc_disp_array.iloc[i].dropna().astype(int).values  # chano
        subplot_num = int(len(direction_str) * 2)

        # Create figure
        fig, ax = plt.subplots(
            subplot_num,
            figsize=(float(plotparams.figsizex), float(plotparams.figsizey)),
            gridspec_kw={"hspace": 0},
            sharex=False,
            sharey=False,
        )
        fig.suptitle(
            f"İzolatör Alt Üst Deplasman - Blok: {blok_str[i]}",
            fontsize=float(plotparams.titlefsize),
        )

        # Adjust the space between the plot title and the figure
        plt.subplots_adjust(
            top=0.95, bottom=0.05, right=0.95, left=0.12
        )  # Adjust the value as needed

        colors = ["#1f77b4", "#d62728", "#ff7f0e"]

        # Store Relative displacements in a array
        iso_rel = []

        # Loop for displacement and difference plots
        for ad in range(2):
            # Loop for the different directions
            for d in range(len(direction_str)):
                d = d + ad * (len(direction_str))

                # Dataframe index no as a string
                dfi1 = str(ib[0])
                dfi2 = str(ib[1])

                # Define the current channel class
                channel1 = channels[dfi1][0]
                channel2 = channels[dfi2][0]

                # Oversample
                data1, time1 = overSample(channel1.data_disp, channel1.fs, 2000)
                data2, time2 = overSample(channel2.data_disp, channel2.fs, 2000)

                # Threshold value
                threshold = 0.02  # as mm, same as displacement unit

                # Find the index where the acceleration exceeds the threshold
                thres_ind1 = next(
                    (i for i, acc in enumerate(data1) if acc > threshold), None
                )
                thres_ind2 = next(
                    (i for i, acc in enumerate(data2) if acc > threshold), None
                )

                if thres_ind2 > thres_ind1:
                    synch_dif = thres_ind2 - thres_ind1

                    # Time synch
                    data2 = data2[synch_dif:]
                    time2 = time2[:-synch_dif]
                    data1 = data1[:-synch_dif]
                    time1 = time1[:-synch_dif]

                elif thres_ind1 > thres_ind2:
                    synch_dif = thres_ind1 - thres_ind2

                    # Time synch
                    data1 = data1[synch_dif:]
                    time1 = time1[:-synch_dif]
                    data2 = data2[:-synch_dif]
                    time2 = time2[:-synch_dif]

                elif thres_ind1 == thres_ind2:
                    pass

                if ad == 0:
                    # PGD of the channel
                    cha_pgd1 = float(round(abs(max(data1, key=abs)), 2))
                    cha_pgd2 = float(round(abs(max(data2, key=abs)), 2))

                    data_label1 = f"Kanal: {channel1.chano} - PGD: {cha_pgd1}mm"
                    data_label2 = f"Kanal: {channel2.chano} - PGD: {cha_pgd2}mm"

                    ax[d].plot(
                        time1,
                        data1,
                        label=data_label1,
                        color=colors[0],
                        lw=float(plotparams.linewidth) * 1.5,
                    )

                    ax[d].plot(
                        time2,
                        data2,
                        label=data_label2,
                        color=colors[1],
                        lw=float(plotparams.linewidth * 0.75),  # ls=(0, (2, 4)),
                    )

                elif ad == 1:
                    # Find the relative displacement
                    data = data2 - data1
                    # Store inside a array
                    iso_rel.append(data)

                    # Peak displacement of the channel
                    cha_pgd = float(round(abs(max(data, key=abs)), 2))
                    data_label = f"Kanal: {channel2.chano}-{channel1.chano} Max Difference: {cha_pgd}mm"

                    ax[d].plot(
                        time1,
                        data,
                        label=data_label,
                        color=colors[2],
                        lw=float(plotparams.linewidth),
                    )

                # Plot grid properties
                ax[d].grid(alpha=0.50, linestyle="--")
                ax[d].tick_params(axis="both", labelsize=float(plotparams.labelfsize))
                ax[d].minorticks_on()

                # Plot legend
                ax[d].legend(
                    title=f"{channel1.direction} Yönü",
                    loc="upper right",
                    prop={"size": float(plotparams.legendfsize)},
                )

                # Increase the number in channel array to plot for direction
                ib = ib + 1

            ib = ib - len(direction_str)

        # Plot axis labels
        ax[1].set_ylabel(f"Deplasman [mm]", fontsize=float(plotparams.labelfsize))
        ax[4].set_ylabel(f"Deplasman [mm]", fontsize=float(plotparams.labelfsize))
        ax[-1].set_xlabel("Zaman", fontsize=float(plotparams.labelfsize))

        # Remove x-axis labels on the subplot located on the right (axs[0, 2] and axs[1, 2])
        ax[0].set_xticklabels([])
        ax[1].set_xticklabels([])
        ax[2].set_xticklabels([])
        ax[3].set_xticklabels([])
        ax[4].set_xticklabels([])

        plt.savefig(
            f"{figure_path_base_top_isolator}/Bottom_Top_Isolator_{blok_str[i]}.png",
            dpi=int(plotparams.dpi),
        )
        plt.close(fig)

        ######################################
        # 2d isolator top view relative displacement
        if isolator_2d == True:
            from matplotlib.colors import Normalize

            # Find the minimum length of the two arrays
            min_length = min(len(iso_rel[0]), len(iso_rel[1]))

            # Crop the longer array to match the minimum length
            data1 = iso_rel[0][:min_length]
            data2 = iso_rel[1][:min_length]

            fig, ax2d = plt.subplots(
                1,
                1,
                figsize=(float(plotparams.figsizex), float(plotparams.figsizex)),
                subplot_kw={"projection": "polar"},
            )
            # fig.tight_layout(pad=2)

            fig.suptitle(
                f"İzolatör Rölatif Deplasman - Blok: {blok_str[i]}",
                fontsize=float(plotparams.titlefsize) + 1,
            )

            deg, rad = coorPolarity(data1, data2)
            d_max = round(max(np.sqrt((data1) ** 2 + (data2) ** 2)), 2)

            # Define a colormap
            cmap = plt.cm.get_cmap("plasma_r")  # plt.cm.viridis viridis_r

            # Normalize the indices to [0, 1] for the colormap
            norm = Normalize(vmin=0, vmax=len(data1) / 2000)

            # Set background color
            ax2d.set_facecolor("lightgray")

            # theta = np.arange(0,6.3, 0.17) #plots a circle
            # r = np.ones(len(theta))*(600)
            # ax2d.plot(theta, r,c='r', linestyle='-',linewidth = 4,zorder=2)

            ax2d.grid(alpha=0.50, linestyle="--")
            ax2d.tick_params(axis="both", labelsize=float(plotparams.labelfsize))
            ax2d.minorticks_on()

            # Use scatter with smaller dots and colormap
            sc = ax2d.scatter(
                deg,
                rad,
                label=f"Max Rölatif\nDeplasman: {d_max}mm",
                c=np.arange(0, len(data1) / 2000, 1 / 2000),
                cmap=cmap,
                s=3,
                linewidth=0,
                alpha=0.9,
            )

            ax2d.set_rlabel_position(120)

            # Add a colorbar
            cbar = plt.colorbar(sc, ax=ax2d)
            cbar.set_label("Zaman [s]", rotation=270, labelpad=20)

            ax2d.legend(prop={"size": float(plotparams.legendfsize) + 1})

            # ax2d.set_ylabel(f"Y Yönü - Deplasman [mm]", fontsize=float(plotparams.labelfsize)+2)
            # ax2d.set_xlabel(f"X Yönü - Deplasman [mm]", fontsize=float(plotparams.labelfsize)+2)

            plt.savefig(
                f"{figure_path_base_top_isolator}/2d_isolator_relative_{blok_str[i]}.png",
                dpi=int(plotparams.dpi),
            )
            plt.close(fig)

        ######################################


def plotArias(channels, params):
    """
    Calculate Arias Intensity and Significant Duration
    - Inputs:
        channel: Channel Class
        params: input file parameter Class
    - Outputs:
        Saves the figures
    """
    from matplotlib.ticker import FuncFormatter

    # Specify the directory path
    figure_path_arias = "outputs/figures/arias"
    # Create the directory
    if not os.path.exists(f"{figure_path_arias}"):
        os.makedirs(f"{figure_path_arias}", exist_ok=True)

    path = "inputs/"
    filename = "plt-arias.txt"

    arias_array = read_csv(f"{path}{filename}", sep=",", header=None)
    nblok, ncol = arias_array.shape

    # Create figure
    fig, ax = plt.subplots(
        nrows=nblok,
        ncols=ncol,
        figsize=(float(plotparams.figsizex), float(plotparams.figsizey)),
        gridspec_kw={"hspace": 0.2, "wspace": 0.05},
        sharex=False,
        sharey=False,
    )
    fig.suptitle(f"Arias Şiddeti", fontsize=float(plotparams.titlefsize))

    # Adjust the space between the plot title and the figure
    plt.subplots_adjust(top=0.92, bottom=0.05, right=0.95)  # Adjust the value as needed

    colors = setcolors(4)

    # Loop for the different bloks e.g. A1, A2, C
    for row in range(nblok):
        ib = arias_array.iloc[row].dropna().astype(int).values  # chano

        # Loop for the different directions (columns)
        for col in range(ncol):
            # Dataframe index no as a string
            dfi = str(ib[col])

            # Define the current channel class
            channel = channels[dfi][0]

            # Arias Data
            ######################################
            arias, aritime, sig_end, sig_start, sig_duration = ariasIntensity(
                channel.data / 0.9806,
                channel.delta,
                channel.t,
            )

            tsmax = absmax(channel.data / 0.9806)
            arimax = max(aritime)

            ax[row][col].set_title(
                f"Blok: {blok_str[row]} - Kanal: {dfi} - {channel.direction} Yönü",
                fontsize=float(plotparams.titlefsize) - 2,
            )

            # Arias Şiddeti
            ax[row][col].plot(
                channel.t,
                aritime,
                label=f"Arias Şiddeti",
                color=colors[col],
                lw=float(plotparams.linewidth) * 2,
            )
            # Zaman Serisi
            ax[row][col].plot(
                channel.t,
                ((channel.data / 0.9806) / (tsmax / arimax * 2)) + arimax / 2,
                color="black",
                alpha=0.2,
                lw=float(plotparams.linewidth),
            )

            ######################################
            # Horizontal dashed lines arias intensity level of %5-%95
            ax[row][col].axhline(
                y=float(aritime[sig_end]), color=colors[2], ls="--", alpha=0.5
            )
            ax[row][col].axhline(
                y=float(aritime[sig_start]), color=colors[2], ls="--", alpha=0.5
            )

            # Fill between %5-%95 arias intensity level
            ax[row][col].fill_between(
                channel.t[sig_start:sig_end],
                aritime[sig_start],
                aritime[sig_start:sig_end],
                step="pre",
                alpha=0.2,
                color=colors[2],
            )

            # Text boxes
            props = dict(boxstyle="round", facecolor="wheat", alpha=0.3)
            ax[row][col].text(
                0.65,
                0.16,
                f"%5  {round(aritime[sig_start], 3)} cm/s",
                transform=ax[row][col].transAxes,
                fontsize=float(plotparams.labelfsize) - 1,
                verticalalignment="top",
                bbox=props,
            )
            ax[row][col].text(
                0.65,
                0.88,
                f"%95  {round(aritime[sig_end], 3)} cm/s",
                transform=ax[row][col].transAxes,
                fontsize=float(plotparams.labelfsize) - 1,
                verticalalignment="top",
                bbox=props,
            )

            textstr = "\n".join(
                (
                    r"$I_A = %.2f  cm/s $" % (arias,),
                    r"$T_d = %.2f s $" % (sig_duration,),
                )
            )

            ax[row][col].text(
                0.7,
                0.55,
                textstr,
                transform=ax[row][col].transAxes,
                fontsize=float(plotparams.labelfsize) - 1,
                verticalalignment="top",
                bbox=props,
            )

            ######################################

            # Plot grid properties
            ax[row][col].grid(alpha=0.50, linestyle="--")
            ax[row][col].tick_params(
                axis="both", labelsize=float(plotparams.labelfsize) + 1
            )
            ax[row][col].minorticks_on()

            # Plot legend
            # ax[row][col].legend(loc="upper right", prop={'size': float(plotparams.legendfsize)+1})

    # Set labels
    ax[1][0].set_ylabel(f"Arias Şiddeti [cm/s]", fontsize=plotparams.labelfsize + 2)
    ax[2][0].set_xlabel("Zaman [s]", fontsize=plotparams.labelfsize + 2)
    ax[2][1].set_xlabel("Zaman [s]", fontsize=plotparams.labelfsize + 2)

    # Remove y-axis labels on the subplot located on the right (axs[0, 2] and axs[1, 2])
    ax[0][1].set_yticklabels([])
    ax[1][1].set_yticklabels([])
    ax[2][1].set_yticklabels([])

    plt.savefig(f"{figure_path_arias}/Arias_Intensity.png", dpi=int(plotparams.dpi))
    plt.close(fig)

from pandas import read_csv
from functions.spectralAccelerationCoefficents import *


class Params:
    def __init__(self):
        path = "inputs/"
        filename = "params.txt"
        filename_peakpicking = "peakpickingparams.txt"
        filename_building = "buildingparams.txt"
        filename_event = "eventparams.txt"

        paramsdf = read_csv(
            f"{path}{filename}", sep="=", header=None, names=["Parameter", "Value"]
        )
        peakpickingparams = read_csv(
            f"{path}{filename_peakpicking}",
            sep="=",
            header=None,
            names=["Parameter", "Value"],
        )
        buildingparams = read_csv(
            f"{path}{filename_building}",
            sep="=",
            header=None,
            names=["Parameter", "Value"],
        )
        eventparams = read_csv(
            f"{path}{filename_event}",
            sep="=",
            header=None,
            names=["Parameter", "Value"],
        )

        # Define parameter variables
        # Channel Filtering
        self.channelfilter = eval(
            str(paramsdf[paramsdf["Parameter"] == "channelfilter"]["Value"].iloc[0])
        )

        # Pulse-like noise filtering
        self.plnoisefilter = eval(
            str(paramsdf[paramsdf["Parameter"] == "plnoisefilter"]["Value"].iloc[0])
        )
        self.plnoisefactor = float(
            paramsdf[paramsdf["Parameter"] == "plnoisefactor"]["Value"].iloc[0]
        )

        # Baseline correction parameters
        self.baseline_state = eval(
            str(paramsdf[paramsdf["Parameter"] == "baseline"]["Value"].iloc[0])
        )
        self.baseline_type = str(
            paramsdf[paramsdf["Parameter"] == "baselinetype"]["Value"].iloc[0]
        )
        self.baseline_order = int(
            paramsdf[paramsdf["Parameter"] == "baselineorder"]["Value"].iloc[0]
        )

        # Filter parameters
        self.filter_state = eval(
            str(paramsdf[paramsdf["Parameter"] == "filter"]["Value"].iloc[0])
        )
        self.filter_type = str(
            paramsdf[paramsdf["Parameter"] == "filtertype"]["Value"].iloc[0]
        )
        self.filter_lowcut = float(
            paramsdf[paramsdf["Parameter"] == "lowcut"]["Value"].iloc[0]
        )
        self.filter_highcut = float(
            paramsdf[paramsdf["Parameter"] == "highcut"]["Value"].iloc[0]
        )
        self.filter_order = int(
            paramsdf[paramsdf["Parameter"] == "order"]["Value"].iloc[0]
        )

        # Acceleration
        self.acc_unit = str(
            paramsdf[paramsdf["Parameter"] == "accelerationunit"]["Value"].iloc[0]
        )

        # Spectrogram
        self.nperseg = float(
            paramsdf[paramsdf["Parameter"] == "spectrogramnperseg"]["Value"].iloc[0]
        )

        # Spectrum
        self.spectrumwindowlenght = float(
            paramsdf[paramsdf["Parameter"] == "spectrumwindowlenght"]["Value"].iloc[0]
        )
        self.spectrumoverlap = int(
            paramsdf[paramsdf["Parameter"] == "spectrumoverlap"]["Value"].iloc[0]
        )
        self.spectrumscale = str(
            paramsdf[paramsdf["Parameter"] == "spectrumscale"]["Value"].iloc[0]
        )

        # Response Spectrum
        self.respdelta = float(
            paramsdf[paramsdf["Parameter"] == "responsespectrumdelta"]["Value"].iloc[0]
        )
        self.respend = float(
            paramsdf[paramsdf["Parameter"] == "responsespectrumend"]["Value"].iloc[0]
        )
        self.respdamping = float(
            paramsdf[paramsdf["Parameter"] == "responsespectrumdamping"]["Value"].iloc[
                0
            ]
        )

        # Peak Picking Parameters
        self.autopeakpicking = eval(
            str(
                peakpickingparams[peakpickingparams["Parameter"] == "autopeakpicking"][
                    "Value"
                ].iloc[0]
            )
        )
        self.semiautopeakpicking = eval(
            str(
                peakpickingparams[
                    peakpickingparams["Parameter"] == "semiautopeakpicking"
                ]["Value"].iloc[0]
            )
        )
        self.numpeaks = int(
            peakpickingparams[peakpickingparams["Parameter"] == "numberofpeaks"][
                "Value"
            ].iloc[0]
        )
        self.intereststart = float(
            peakpickingparams[peakpickingparams["Parameter"] == "intereststart"][
                "Value"
            ].iloc[0]
        )
        self.interestend = float(
            peakpickingparams[peakpickingparams["Parameter"] == "interestend"][
                "Value"
            ].iloc[0]
        )
        self.horizontaldistance = float(
            peakpickingparams[peakpickingparams["Parameter"] == "horizontaldistance"][
                "Value"
            ].iloc[0]
        )
        self.prominancefactor = float(
            peakpickingparams[peakpickingparams["Parameter"] == "prominancefactor"][
                "Value"
            ].iloc[0]
        )
        self.semiautorange = float(
            peakpickingparams[peakpickingparams["Parameter"] == "semiautorange"][
                "Value"
            ].iloc[0]
        )

        # Building Parameters
        self.latitude = float(
            buildingparams[buildingparams["Parameter"] == "latitude"]["Value"].iloc[0]
        )
        self.longitude = float(
            buildingparams[buildingparams["Parameter"] == "longitude"]["Value"].iloc[0]
        )
        self.vs30 = int(
            buildingparams[buildingparams["Parameter"] == "vs30"]["Value"].iloc[0]
        )
        self.dd1_ss = float(
            buildingparams[buildingparams["Parameter"] == "dd1_ss"]["Value"].iloc[0]
        )
        self.dd1_s1 = float(
            buildingparams[buildingparams["Parameter"] == "dd1_s1"]["Value"].iloc[0]
        )
        self.dd2_ss = float(
            buildingparams[buildingparams["Parameter"] == "dd2_ss"]["Value"].iloc[0]
        )
        self.dd2_s1 = float(
            buildingparams[buildingparams["Parameter"] == "dd2_s1"]["Value"].iloc[0]
        )
        self.dd3_ss = float(
            buildingparams[buildingparams["Parameter"] == "dd3_ss"]["Value"].iloc[0]
        )
        self.dd3_s1 = float(
            buildingparams[buildingparams["Parameter"] == "dd3_s1"]["Value"].iloc[0]
        )
        self.dd4_ss = float(
            buildingparams[buildingparams["Parameter"] == "dd4_ss"]["Value"].iloc[0]
        )
        self.dd4_s1 = float(
            buildingparams[buildingparams["Parameter"] == "dd4_s1"]["Value"].iloc[0]
        )

        self.soiltype = str(Vs30toSoiltype(self.vs30))
        self.dd1_sds = float(CalculateSds(self.dd1_ss, self.soiltype))
        self.dd1_sd1 = float(CalculateSd1(self.dd1_s1, self.soiltype))
        self.dd2_sds = float(CalculateSds(self.dd2_ss, self.soiltype))
        self.dd2_sd1 = float(CalculateSd1(self.dd2_s1, self.soiltype))
        self.dd3_sds = float(CalculateSds(self.dd3_ss, self.soiltype))
        self.dd3_sd1 = float(CalculateSd1(self.dd3_s1, self.soiltype))
        self.dd4_sds = float(CalculateSds(self.dd4_ss, self.soiltype))
        self.dd4_sd1 = float(CalculateSd1(self.dd4_s1, self.soiltype))

        # Event Parameters
        self.eq_latitude = float(
            eventparams[eventparams["Parameter"] == "eq_latitude"]["Value"].iloc[0]
        )
        self.eq_longitude = float(
            eventparams[eventparams["Parameter"] == "eq_longitude"]["Value"].iloc[0]
        )
        self.eventdate = str(
            eventparams[eventparams["Parameter"] == "date"]["Value"].iloc[0]
        )
        self.eventtime = str(
            eventparams[eventparams["Parameter"] == "time"]["Value"].iloc[0]
        )
        self.magnitude = float(
            eventparams[eventparams["Parameter"] == "magnitude"]["Value"].iloc[0]
        )
        self.location = str(
            eventparams[eventparams["Parameter"] == "location"]["Value"].iloc[0]
        )


class PlotParams:
    def __init__(self):
        path = "inputs"
        filename = "/plotparams.txt"

        plotparamsdf = read_csv(
            f"{path}{filename}", sep="=", header=None, names=["Parameter", "Value"]
        )

        # Plot switches
        self.plottimeseries = str(
            plotparamsdf[plotparamsdf["Parameter"] == "plottimeseries"]["Value"].iloc[0]
        )
        self.plotspectrogram = str(
            plotparamsdf[plotparamsdf["Parameter"] == "plotspectrogram"]["Value"].iloc[
                0
            ]
        )
        self.plotspectrum = str(
            plotparamsdf[plotparamsdf["Parameter"] == "plotspectrum"]["Value"].iloc[0]
        )

        # Define plot parameter variables
        self.figsizex = float(
            plotparamsdf[plotparamsdf["Parameter"] == "figsizex"]["Value"].iloc[0]
        )
        self.figsizey = float(
            plotparamsdf[plotparamsdf["Parameter"] == "figsizey"]["Value"].iloc[0]
        )
        self.titlefsize = float(
            plotparamsdf[plotparamsdf["Parameter"] == "titlefsize"]["Value"].iloc[0]
        )
        self.labelfsize = float(
            plotparamsdf[plotparamsdf["Parameter"] == "labelfsize"]["Value"].iloc[0]
        )
        self.legendfsize = float(
            plotparamsdf[plotparamsdf["Parameter"] == "legendfsize"]["Value"].iloc[0]
        )
        self.linewidth = float(
            plotparamsdf[plotparamsdf["Parameter"] == "linewidth"]["Value"].iloc[0]
        )
        self.dpi = float(
            plotparamsdf[plotparamsdf["Parameter"] == "dpi"]["Value"].iloc[0]
        )

        # Spectrum Properties
        self.spectrumxlim = float(
            plotparamsdf[plotparamsdf["Parameter"] == "spectrumxlim"]["Value"].iloc[0]
        )
        self.spectrumxscale = str(
            plotparamsdf[plotparamsdf["Parameter"] == "spectrumxscale"]["Value"].iloc[0]
        )
        self.spectrumyscale = str(
            plotparamsdf[plotparamsdf["Parameter"] == "spectrumyscale"]["Value"].iloc[0]
        )

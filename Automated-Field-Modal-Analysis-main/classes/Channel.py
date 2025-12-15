class Channel:
    def __init__(self, channeltdms):
        import pandas as pd
        import re

        # Channel properties
        self.name = channeltdms.name

        # self.sensor_type = channeltdms.properties["SensorType"]
        # self.unit_string = channeltdms.properties["unit_string"]
        # self.sensor_id = channeltdms.properties["SensorID"]
        # self.calibration_id = channeltdms.properties["CalibrationID"]
        # self.filter_id = channeltdms.properties["FilterID"]
        self.start_time = channeltdms.properties["wf_start_time"]
        self.start_datetime = (
            pd.Timestamp(self.start_time) + pd.DateOffset(hours=3)
        ).to_pydatetime()
        self.formatted_start_datetime = self.start_datetime.strftime("%Y_%m_%d_%H")
        self.start_offset = channeltdms.properties["wf_start_offset"]
        self.fs = channeltdms.properties["wf_samples"]
        self.delta = 1 / self.fs

        separators = r"[_,-]"
        # self.level, self.level_info, self.direction = re.split(separators, self.name)
        # self.level, self.level_info, self.direction = re.split(separators, self.name)

        # self.level = str(self.level_info)
        # self.level_info = str(self.level_info)
        # self.direction = str(self.direction[0])
        self.chano = str(self.name.split("[")[-1][:-1])

        # Data and time domain of the record
        self.t = channeltdms.time_track()
        self.npts = len(self.t)
        self.t_datetime = pd.date_range(
            self.start_datetime, periods=self.npts, freq=f"{self.delta}S"
        )
        self.data = channeltdms[:]

import pandas as pd
from matplotlib import pyplot as plt
from statsmodels.tsa.arima.model import ARIMA
import warnings

warnings.filterwarnings("ignore")
file_path = "mydata.asc"

with open(file_path, "r") as file:
    lines = file.readlines()

intl = lines[28]
dat = lines[2]
tim = lines[3]
interval = float(intl.split(": ")[1].strip())
date = int(dat.split(": ")[1].strip())
time = int(tim.split(": ")[1].strip())
print(time)


def plus(time):
    time = str(time)
    hour = int(time[0:2])
    min = int(time[2:4])
    sec = int(time[4:])
    if sec >= (60 - interval):
        sec = sec + interval - 60
        if min == 59:
            min = 0
            hour += 1
        else:
            min += 1
    else:
        sec += interval

    if hour == 0:
        hour = "00"
    if min == 0:
        min = "00"
    if sec == 0:
        sec = "00"

    hour = str(hour)
    min = str(min)
    sec = str(sec)
    s = ""
    s = hour + min + sec
    return s


x = []
y = []
x0 = interval

for i in lines:
    if lines.index(i) >= 64:
        a = float(i)
        y += [a]
        x += [x0]
        x0 = x0 + interval
        x0 = round(x0, 3)

i = 0

data_series = pd.Series(y)


# Modelin özet bilgilerini yazdırma


plt.figure(figsize=(16, 9))
plt.plot(x, y)
while i < len(y) - 500:
    mean = sum(y[i : i + 500]) / 500
    plt.axhline(
        y=mean,
        xmin=x[i] / (max(x) - min(x)),
        xmax=x[i + 500] / (max(x) - min(x)),
        color="green",
        linestyle="--",
        linewidth=1,
        label=f"Mean = {mean:.2f}",
    )
    i += 500


model = ARIMA(
    data_series, order=(5, 1, 0)
)  # Burada (p, d, q) parametrelerini ayarlayabilirsiniz
model_fit = model.fit()
print(model_fit.summary())
# Gelecek değerleri tahmin etme
forecast_steps = 100  # Tahmin edilecek adım sayısı
forecast = model_fit.forecast(steps=forecast_steps)

forecast_x = [x[-1] + interval * i for i in range(1, forecast_steps + 1)]

# Tahmin edilen değerleri grafiğe ekleme
plt.plot(forecast_x, forecast, label="Forecast", color="red")

plt.show()

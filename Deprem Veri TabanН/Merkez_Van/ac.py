import pandas as pd
from matplotlib import pyplot as plt
from statsmodels.tsa.arima.model import ARIMA
import warnings
warnings.filterwarnings('ignore')

data = pd.read_csv('/home/furkan/Desktop/Deprem Veri TabanН/Van_csv/mydata.csv')
intl = data.iloc[27,0]
interval = float(intl.split(': ')[1].strip())
data = data.iloc[63:]

data = data.iloc[]

x = []
y = []
x0 = interval

for i in data.iloc[:,0]:  
    a = float(i)
    y+=[a]
    x+=[x0]
    x0 = x0+interval
    x0 = round(x0,3)

plt.figure(figsize=(16, 9))
plt.plot(x,y)

i = 0
while i<len(y)-500:
    mean = sum(y[i:i+500]) / 500
    plt.axhline(y=mean, xmin = x[i]/(max(x)-min(x)), xmax = x[i+500]/(max(x)-min(x)), color='green', linestyle='--', linewidth=1, label=f'Mean = {mean:.2f}')
    i += 500
plt.show()
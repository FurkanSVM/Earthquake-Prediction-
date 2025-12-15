import numpy as np
import pandas as pd
import statsmodels.api as sm

data = pd.read_csv("/home/furkan/Desktop/Deprem Veri TabanН/Van_csv/mydata.csv")
data = data.iloc[63:]
print(data)
data.interpolate(method="linear", inplace=True)
df = pd.DataFrame(data, columns=["TimeSeries"])
missing_values = data.isnull().sum()
print("Missing values:\n", missing_values)

import pandas as pd
import numpy as np
from glob import glob

# read data from rain gauges

fin = glob('pr_daily_funceme_19730101_*.asc')[-1]
date_end = fin.split('_')[-1][:-4]

dt = pd.date_range('19730101', date_end)

# Assuming the file is named 'rain_data.txt' and is in the same directory as your script
df = pd.read_csv(fin, sep=' ', header=None)
# save the code and the coordinates of the rain gauges.
codlonlat = df.iloc[:,0:3]
cod = df.iloc[:,0].values

# get the data of the rain gauges and set the date as index.
df = df.iloc[:,3:].T.set_index(dt)

# I want to rename the columns with the code of the rain gauge.
df.columns = cod

#
df = df.replace(-999.0, np.nan)
#df = df.resample('ME').agg(lambda x: x.sum() if x.count() >= 21 else np.nan)

#df = df.loc[(df.index.month >= 2) & (df.index.month <= 5)]
df = df.resample('YE').agg(lambda x: x.sum() if x.count() >= 270 else np.nan)

# Step 1: Extract year, month, and day from the index
df['year'] = pd.to_datetime(df.index.year, format='%Y')

df.set_index('year', inplace=True)

dfa = df['1974':'2024']

dfmean = dfa.agg(lambda x: x.mean() if x.count() >= 20 else np.nan)
dfmean.name = 'mean'
dfmean = dfmean.rename({0 :'code'})
# I want to sort the rain gauges by the mean of the rain gauge.
dfmean = dfmean.sort_values(ascending=False)
# I want to set the code as index.
print(dfmean.head(5))
# print(dfmean.index)
# dfmean['code'] = cod
# dfmean = dfmean.set_index('code')

# print(dfmean)

# dfmean = dfmean.T.sort_values(ascending=False).T

# print(dfmean.loc[735])
# exit()

'''
# Step 2: Combine year, month, and day into a single datetime column
df['date'] = pd.to_datetime(df[['year', 'month', 'day']])

# Step 3: Set the datetime column as the index
df.set_index('date', inplace=True)

# Drop the original year, month, and day columns as they are no longer needed
df.drop(columns=['year', 'month', 'day'], inplace=True)

# Display the DataFrame
df = df.resample('1M').agg(lambda x: x.sum(skipna=False))

dffma = df.loc[(df.index.month >= 2) & (df.index.month <= 4)]
df = dffma['1981':'2010']
df = df.groupby([df.index.year]).sum()
df.to_csv('fma-8110.csv')
'''
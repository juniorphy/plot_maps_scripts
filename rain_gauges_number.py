import pandas as pd


file_path = 'postos_daily_funceme_obs_19730101_recente_thiessen_ceara.asc'

df = pd.read_csv(file_path, sep=' ', header=None, names=['year', 'month', 'day', 'ngauges'])


df['date'] = pd.to_datetime(df[['year', 'month', 'day']])


df.set_index('date', inplace=True)


# Group by 10-year intervals and print the maximum number of rain gauges in each interval   

dfmax = df['ngauges'].resample('YE').max()

df10y = dfmax.groupby(dfmax.index.year // 10  * 10 ).mean().astype(int) + 1  # Group by decade and calculate the mean, then convert to integer
print(df10y)

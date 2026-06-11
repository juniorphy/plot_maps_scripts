import pandas as pd

# Step 1: Read the file into a DataFrame
# Assuming the file is named 'rain_data.txt' and is in the same directory as your script
file_path = 'pr_daily_funceme_obs_19730101_recente_thiessen_ceara.asc'
df = pd.read_csv(file_path, sep=' ', header=None, names=['year', 'month', 'day', 'rain'])

# Step 2: Combine year, month, and day into a single datetime column
df['date'] = pd.to_datetime(df[['year', 'month', 'day']])

# Step 3: Set the datetime column as the index
df.set_index('date', inplace=True)

# Drop the original year, month, and day columns as they are no longer needed
df.drop(columns=['year', 'month', 'day'], inplace=True)

# Display the DataFrame
df_mon = df.resample('1ME').agg(lambda x: x.sum(skipna=False))
df_annual = df.resample('1YE').agg(lambda x: x.sum(skipna=False))

df_mon.to_csv("pr_ceara_acumulado_mensal.csv",float_format="%.1f")
df_annual.to_csv("pr_ceara_acumulado_anual.csv", float_format="%.1f")

exit()


dffma = df.loc[(df.index.month >= 2) & (df.index.month <= 4)]
df = dffma['1981':'2010']
df = df.groupby([df.index.year]).sum()
df.to_csv('fma-8110.csv')

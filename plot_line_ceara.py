import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def filter121(x):
    weights = np.array([0.25, 0.5, 0.25])
    
    x = x.rolling(window=3, center=True, min_periods=1).apply(
    lambda x: np.sum(weights[:len(x)] * x), raw=True )

    return x


df = pd.read_csv(
    "pr_daily_funceme_obs_19730101_20250525_thiessen_ceara.asc",
    sep=r"\s+", usecols=[0, 1, 2, 3],
    names=["ano", "mes", "dia", "prec"],
    header=None, na_values="nan"
)


df["date"] = pd.to_datetime(df.rename(columns={"ano": "year", "mes": "month", "dia": "day"})[["year", "month", "day"]])
df.set_index("date", inplace=True)

# Remove colunas ano, mes e dia
df.drop(columns=["ano", "mes", "dia"], inplace=True)
test = df["1981-01-01":"2010-12-31"]
precdailymean = test["prec"].mean()
# compute daily average over all years.
# Create a new DataFrame to store the daily climatology
daily_climatology = test.copy()
daily_climatology["doy"] = test.index.strftime("%m-%d")
daily_climatology = daily_climatology.groupby("doy")["prec"].mean().reindex(
    pd.date_range("2024-01-01", "2024-12-31").strftime("%m-%d"))


## Smooth the climatology using a rolling window

daily_climatology = daily_climatology.reindex(
    pd.date_range("2024-01-01", "2024-12-31").strftime("%m-%d"), fill_value=np.nan)


daily_climatology = pd.concat([daily_climatology.iloc[-1:], daily_climatology, daily_climatology.iloc[:1]])
daily_climatology = filter121(daily_climatology)

daily_climatology = daily_climatology.iloc[1:-1]  # Remove the extra rows added for cyclic behavior


hist = df[(df.index >= "1981-01-01") & (df.index <= "2010-12-31")].copy()

hist["dia_ano"] = hist.index.strftime("%m-%d")

climatologia = hist.groupby("dia_ano")["prec"].mean().reindex(
    pd.date_range("2024-01-01", "2024-12-31").strftime("%m-%d")
)

# i want remove 02-29 from daily_climatology. 
daily_climatology = daily_climatology[daily_climatology.index != "02-29"]


#print(daily_climatology)


# Ajustes do gráfico

obs_2025 = df[(df.index >= "2025-01-01") & (df.index <= "2025-05-25")].copy()
obs_2025["doy"] = obs_2025.index.strftime("%m-%d")
obs_2025.set_index("doy", inplace=True)
obs_2025 = obs_2025.rename(columns={"prec": "observed"})

clima_match = daily_climatology.loc[obs_2025.index].rename("climatology")  #.reset_index(obs_2025.index.strftime("%m-%d"))
obs_match = obs_2025.copy()

pr_match = pd.concat([obs_match, clima_match], axis=1) #.rename(columns={ 0: "observed",
                                                       #                1: "climatology" })

obs = pr_match["observed"]
clima = pr_match["climatology"]

plt.figure(figsize=(15, 5))
#obs=obs["01-01":"06-30"]
#clima=clima["01-01":"06-30"]
#print(obs.index)
index = pr_match.index
plt.plot(index, clima, label="Climatologia (1981–2010)", color="black", linewidth=2)
plt.plot(index, obs, label="Observado 2025", color="black", linestyle="--" )

plt.fill_between(index, obs, clima,
                 where=(obs > clima),
                 interpolate=True, color='blue', alpha=0.2)

plt.fill_between(index, obs, clima,
                 where=(obs < clima),
                 interpolate=True, color='red', alpha=0.2)

plt.title("Precipitação Diária Observada em 2025 vs Climatologia (1981–2010) – Ceará")
plt.xlabel("Data")
plt.ylabel("Precipitação (mm)")
plt.xticks(rotation=90)
plt.legend()
plt.tight_layout()
plt.show()

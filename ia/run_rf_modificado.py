import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
from sklearn.metrics import mean_absolute_error

# =====================================================
# LEITURA
# =====================================================

df = pd.read_csv(
    "pr_monthly_funceme_obs_19730101_recente_thiessen_ceara.asc",
    sep=r"\s+",
    header=None,
    names=[
        "year",
        "month",
        "day",
        "rain"
    ]
)

df["date"] = pd.to_datetime(
    dict(
        year=df.year,
        month=df.month,
        day=df.day
    )
)

df = (
    df
    .sort_values("date")
    .reset_index(drop=True)
)

# =====================================================
# CLIMATOLOGIA MENSAL 1981-2010
# =====================================================

clim = df[
    (df.year >= 1981)
    &
    (df.year <= 2010)
]

monthly_clim = (
    clim
    .groupby("month")["rain"]
    .mean()
)

# =====================================================
# ANOMALIA MENSAL
# =====================================================

df["anom"] = (
    df["rain"]
    -
    df["month"].map(monthly_clim)
)

# =====================================================
# CLIMATOLOGIA SAZONAL
# =====================================================

season_clim = {}

jfm = []
fma = []
fmam = []
mam = []
amj = []

for yr in range(1981, 2011):

    y = df[df.year == yr]

    if len(y) < 12:
        continue

    jan = y[y.month == 1]["rain"]
    feb = y[y.month == 2]["rain"]
    mar = y[y.month == 3]["rain"]
    apr = y[y.month == 4]["rain"]
    may = y[y.month == 5]["rain"]
    jun = y[y.month == 6]["rain"]

    if len(jan) and len(feb) and len(mar):
        jfm.append(
            jan.iloc[0]
            + feb.iloc[0]
            + mar.iloc[0]
        )

    if len(feb) and len(mar) and len(apr):
        fma.append(
            feb.iloc[0]
            + mar.iloc[0]
            + apr.iloc[0]
        )

    if len(feb) and len(mar) and len(apr) and len(may):
        fmam.append(
            feb.iloc[0]
            + mar.iloc[0]
            + apr.iloc[0]
            + may.iloc[0]
        )

    if len(mar) and len(apr) and len(may):
        mam.append(
            mar.iloc[0]
            + apr.iloc[0]
            + may.iloc[0]
        )

    if len(apr) and len(may) and len(jun):
        amj.append(
            apr.iloc[0]
            + may.iloc[0]
            + jun.iloc[0]
        )

season_clim["JFM"] = np.mean(jfm)
season_clim["FMA"] = np.mean(fma)
season_clim["FMAM"] = np.mean(fmam)
season_clim["MAM"] = np.mean(mam)
season_clim["AMJ"] = np.mean(amj)


# =====================================================
# CONSTRUÇÃO DAS AMOSTRAS
# =====================================================

season_map = {
    12: "JFM",
     1: "FMA",
     2: "MAM",
     3: "AMJ",
     4: "FMAM"
}

samples = []

for i in range(36, len(df)-3):

    month = df.loc[i, "month"]

    if month not in [12,1,2,3,4]:
        continue

    season = season_map[month]

    target = (
        df.loc[i+1, "rain"]
        +
        df.loc[i+2, "rain"]
        +
        df.loc[i+3, "rain"]
    )

    target_anom = (
        target
        -
        season_clim[season]
    )

    samples.append(
        {
            "date": df.loc[i, "date"],
            "season": season,
            "target": target,
            "target_anom": target_anom
        }
    )

samples = pd.DataFrame(samples)

# =====================================================
# BUILD XY
# =====================================================

def build_xy(window):

    X = []
    y = []

    dates = []
    seasons = []


    for _, row in samples.iterrows():

        if row["season"] != "FMA":
            continue

        target_date = row["date"]

        idx = df.index[
            df["date"] == target_date
        ][0]

        x = df.loc[
            idx-window:idx-1,
            "anom"
        ].values

        if len(x) != window:
            continue

        X.append(x)

        y.append(
            row["target_anom"]
        )

        dates.append(
            row["date"]
        )

        seasons.append(
            row["season"]
        )

    return (
        np.array(X),
        np.array(y),
        np.array(dates),
        np.array(seasons)
    )

# =====================================================
# MÉTRICAS
# =====================================================

def nse(obs, sim):

    return 1 - (

        np.sum(
            (obs-sim)**2
        )

        /

        np.sum(
            (obs-np.mean(obs))**2
        )

    )


def kge(obs, sim):

    r = np.corrcoef(
        obs,
        sim
    )[0,1]

    alpha = (
        np.std(sim)
        /
        np.std(obs)
    )

    beta = (
        np.mean(sim)
        /
        np.mean(obs)
    )

    return (

        1

        -

        np.sqrt(

            (r-1)**2

            +

            (alpha-1)**2

            +

            (beta-1)**2

        )

    )

# =====================================================
# JANELA
# =====================================================

WINDOW = 10

X,y,dates,seasons = build_xy(WINDOW)


print()
print("Shape X:", X.shape)
print("Shape y:", y.shape)


years = pd.to_datetime(
    dates
).year

train = ( (years >= 1974) & (years <= 2012) )

valid = (
    (years >= 2013)
    &
    (years <= 2026)
)

print()
print("Treino :", np.sum(train))
print("Valida :", np.sum(valid))

#test = years >= 2013

X_train = X[train]
y_train = y[train]

X_valid = X[valid]
y_valid = y[valid]

#X_test = X[test]
#y_test = y[test]

dates_valid = dates[valid]
seasons_valid = seasons[valid]

print()
print("Anos treino:")
print(sorted(np.unique(years[train])))

print()
print("Anos valid:")
print(sorted(np.unique(years[valid])))

# =====================================================
# RANDOM FOREST
# =====================================================

model = RandomForestRegressor(

    n_estimators=500,

    max_depth=3,

    random_state=42

)

print("""\n
    Informações do modelo:
    n_estimators=500
    max_depth=3
    random_state=42
""")

model.fit(
    X_train,
    y_train
)

pred_train = model.predict(X_train)

rmse_train = np.sqrt(
    mean_squared_error(
        y_train,
        pred_train
    )
)

mae_train = mean_absolute_error(
    y_train,
    pred_train
)

print()
print("===== TREINO =====")

print(
    "RMSE treino:",
    round(rmse_train,2)
)

print(
    "MAE treino:",
    round(mae_train,2)
)


print()
print(
    "Importancia das variaveis:"
)
print(
    model.feature_importances_
)

print()
print("Random Forest treinado.")

# =====================================================
# PREVISÕES
# =====================================================

pred = model.predict(
    X_valid
)

print()
print("===== DIAGNOSTICO VALIDACAO =====")

print("Media observado:", round(np.mean(y_valid),2))
print("Media previsto :", round(np.mean(pred),2))

print("STD observado  :", round(np.std(y_valid),2))
print("STD previsto   :", round(np.std(pred),2))

print("Min observado  :", round(np.min(y_valid),2))
print("Max observado  :", round(np.max(y_valid),2))

print("Min previsto   :", round(np.min(pred),2))
print("Max previsto   :", round(np.max(pred),2))

pred_clim = np.zeros_like(
    y_valid
)

print()
print("Media y_train :", np.mean(y_train))
print("Media y_valid :", np.mean(y_valid))

print()
print("STD y_train :", np.std(y_train))
print("STD y_valid :", np.std(y_valid))

print()
print("Min y_train :", np.min(y_train))
print("Max y_train :", np.max(y_train))

print("Min y_valid :", np.min(y_valid))
print("Max y_valid :", np.max(y_valid))

print()
print(
    "Media erro :",
    round(np.mean(pred - y_valid),2)
)

print(
    "STD erro :",
    round(np.std(pred - y_valid),2)
)


# =====================================================
# MÉTRICAS RF
# =====================================================

rmse = np.sqrt(
    mean_squared_error(
        y_valid,
        pred
    )
)

mae = mean_absolute_error(
    y_valid,
    pred
)

corr = np.corrcoef(
    y_valid,
    pred
)[0,1]

if np.isnan(corr):
    corr = -999

nse_val = nse(
    y_valid,
    pred
)

kge_val = kge(
    y_valid,
    pred
)

print()
print("===== RANDOM FOREST =====")

print(
    "RMSE:",
    round(rmse,2)
)

print(
    "MAE:",
    round(mae,2)
)

print(
    "CORR:",
    round(corr,2)
)

print(
    "NSE:",
    round(nse_val,2)
)

print(
    "KGE:",
    round(kge_val,2)
)

# =====================================================
# MÉTRICAS CLIMATOLOGIA
# =====================================================

rmse_clim = np.sqrt(
    mean_squared_error(
        y_valid,
        pred_clim
    )
)

mae_clim = mean_absolute_error(
    y_valid,
    pred_clim
)

print()
print("===== CLIMATOLOGIA =====")

print(
    "RMSE:",
    round(rmse_clim,2)
)

print(
    "MAE:",
    round(mae_clim,2)
)

# =====================================================
# RESULTADOS
# =====================================================

out = pd.DataFrame({

    "date": dates_valid,
    "season": seasons_valid,
    "obs": y_valid,
    "pred": pred,
    "error": pred-y_valid

})


out.to_csv(
    "previsoes_random_forest.csv",
    index=False
)

print()
print(
    "Arquivo salvo:"
)

print(
    "previsoes_random_forest.csv"
)
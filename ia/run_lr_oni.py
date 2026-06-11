import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.linear_model import LinearRegression

#from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error

# =====================================================
# CHUVA
# =====================================================

df = pd.read_csv(
    "pr_monthly_funceme_obs_19730101_recente_thiessen_ceara.asc",
    sep=r"\s+",
    header=None,
    names=["year","month","day","rain"]
)

# =====================================================
# FMA OBSERVADO
# =====================================================

fma = []

for yr in sorted(df["year"].unique()):

    feb = df[(df.year == yr) & (df.month == 2)]["rain"]
    mar = df[(df.year == yr) & (df.month == 3)]["rain"]
    apr = df[(df.year == yr) & (df.month == 4)]["rain"]

    if len(feb) and len(mar) and len(apr):

        total = (
            feb.iloc[0]
            + mar.iloc[0]
            + apr.iloc[0]
        )

        fma.append(
            {
                "year": yr,
                "fma_rain": total
            }
        )

fma = pd.DataFrame(fma)

# =====================================================
# CLIMATOLOGIA FMA 1981-2010
# =====================================================

clim_fma = fma[
    (fma.year >= 1981)
    &
    (fma.year <= 2010)
]["fma_rain"].mean()

fma["target_anom"] = (
    fma["fma_rain"]
    -
    clim_fma
)

# =====================================================
# ONI
# =====================================================

oni = pd.read_csv(
    "oni.ascii.txt",
    sep=r"\s+"
)

aso = oni[
    oni["SEAS"] == "ASO"
][["YR","ANOM"]].copy()

aso.columns = [
    "oni_year",
    "oni_aso"
]

aso["year"] = (
    aso["oni_year"] + 1
)


son = oni[
    oni["SEAS"] == "SON"
][["YR","ANOM"]].copy()

son.columns = [
    "oni_year",
    "oni_son"
]

son["year"] = (
    son["oni_year"] + 1
)


ond = oni[
    oni["SEAS"] == "OND"
][["YR","ANOM"]].copy()

ond.columns = [
    "oni_year",
    "oni_ond"
]

ond["year"] = (
    ond["oni_year"] + 1
)

# =====================================================
# MERGE
# =====================================================

data = pd.merge(
    fma,
    aso[["year","oni_aso"]],
    on="year",
    how="inner"
)

data = pd.merge(
    data,
    son[["year","oni_son"]],
    on="year",
    how="inner"
)

data = pd.merge(
    data,
    ond[["year","oni_ond"]],
    on="year",
    how="inner"
)

print()
print(data.head())  

print()
print("Total anos:", len(data))

# =====================================================
# TREINO E VALIDACAO
# =====================================================

years = data["year"].values

train = (
    (years >= 1974)
    &
    (years <= 2012)
)

valid = (
    (years >= 2013)
    &
    (years <= 2026)
)

#X_train = data.loc[train, ["oni_ond"]].values
y_train = data.loc[train, "target_anom"].values

#X_valid = data.loc[valid, ["oni_ond"]].values
y_valid = data.loc[valid, "target_anom"].values

X_train = data.loc[
    train,
    [
        #"oni_aso",
        #"oni_son",
        "oni_ond"
    ]
].values

X_valid = data.loc[
    valid,
    [
        #"oni_aso",
        #"oni_son",
        "oni_ond"
    ]
].values


print()
print("Treino :", len(y_train))
print("Valida :", len(y_valid))

# =====================================================
# RANDOM FOREST
# =====================================================

model = LinearRegression()

model.fit(
    X_train,
    y_train
)

print()
print("Coeficientes:")

# print(
#     "ASO:",
#     model.coef_[0]
# )

# print(
#     "SON:",
#     model.coef_[1]
# )

print(
    "OND:",
    model.coef_[0]
)

print(
    "Intercepto:",
    model.intercept_
)


pred = model.predict(
    X_valid
)

pred_clim = np.zeros_like(
    y_valid
)

# =====================================================
# METRICAS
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
print("===== LR + ENSO =====")

print("RMSE :", round(rmse,2))
print("MAE  :", round(mae,2))
print("CORR :", round(corr,2))

print()
print("===== CLIMATOLOGIA =====")

print("RMSE :", round(rmse_clim,2))
print("MAE  :", round(mae_clim,2))

out = data.loc[valid, ["year"]].copy()

out["obs"] = y_valid
out["pred"] = pred

# out["oni_aso"] = X_valid[:,0]
# out["oni_son"] = X_valid[:,1]
out["oni_ond"] = X_valid[:,0]

out.to_csv(
    "previsoes_rf_oni.csv",
    index=False
)
plt.scatter(data["oni_ond"], data["target_anom"])
plt.show()
print()
print("Arquivo salvo: previsoes_rf_oni.csv")

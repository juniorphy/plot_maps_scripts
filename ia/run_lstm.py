import pandas as pd
import numpy as np

from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error
from sklearn.metrics import mean_absolute_error

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM
from tensorflow.keras.layers import Dense
from tensorflow.keras.callbacks import EarlyStopping
import tensorflow as tf

# iniciando sementes
np.random.seed(42)
tf.random.set_seed(42)

# =====================================================
# CONSTRUÇÃO DAS MATRIZES X E Y
# =====================================================

def build_xy(window):

    X = []
    y = []

    dates = []
    seasons = []

    for _, row in samples.iterrows():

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

    X = np.array(X)

    y = np.array(y)

    dates = np.array(dates)

    seasons = np.array(seasons)

    return (
        X,
        y,
        dates,
        seasons
    )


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
    .groupby("month")
    ["rain"]
    .mean()
)

# print("\nClimatologia mensal")
# print(monthly_clim)

# =====================================================
# ANOMALIA MENSAL
# =====================================================

df["anom"] = (
    df["rain"]
    -
    df["month"].map(
        monthly_clim
    )
)

# print("\nPrimeiras anomalias")
# print(
#     df[
#         [
#             "date",
#             "rain",
#             "anom"
#         ]
#     ].head(20)
# )

# =====================================================
# CLIMATOLOGIAS JFM/FMA/MAM/AMJ
# =====================================================

season_clim = {}

jfm = []
fma = []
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

    if (
        len(jan)
        and len(feb)
        and len(mar)
    ):
        jfm.append(
            jan.iloc[0]
            +
            feb.iloc[0]
            +
            mar.iloc[0]
        )

    if (
        len(feb)
        and len(mar)
        and len(apr)
    ):
        fma.append(
            feb.iloc[0]
            +
            mar.iloc[0]
            +
            apr.iloc[0]
        )

    if (
        len(mar)
        and len(apr)
        and len(may)
    ):
        mam.append(
            mar.iloc[0]
            +
            apr.iloc[0]
            +
            may.iloc[0]
        )

    if (
        len(apr)
        and len(may)
        and len(jun)
    ):
        amj.append(
            apr.iloc[0]
            +
            may.iloc[0]
            +
            jun.iloc[0]
        )

season_clim["JFM"] = np.mean(jfm)
season_clim["FMA"] = np.mean(fma)
season_clim["MAM"] = np.mean(mam)
season_clim["AMJ"] = np.mean(amj)

print("\nClimatologia sazonal")
print(season_clim)

# =====================================================
# CONSTRUÇÃO DAS AMOSTRAS
# =====================================================

season_map = {
    12: "JFM",
     1: "FMA",
     2: "MAM",
     3: "AMJ"
}

samples = []

for i in range(36, len(df)-3):

    month = df.loc[i, "month"]

    if month not in [12,1,2,3]:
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
            "date":
                df.loc[i, "date"],

            "season":
                season,

            "target":
                target,

            "target_anom":
                target_anom
        }
    )

samples = pd.DataFrame(samples)

# print("\nPrimeiras amostras")
# print(samples.head(20))

# print("\nÚltimas amostras")
# print(samples.tail(20))

# print("\nTotal de amostras")
# print(len(samples))

# print("\nPor trimestre")
# print(
#     samples["season"]
#     .value_counts()
# )

years = pd.to_datetime(samples["date"]).dt.year

# print("Treino :", np.sum(years <= 2011))
# print("Valida :", np.sum((years >= 2012) & (years <= 2021)))
# print("Teste  :", np.sum(years >= 2022))


# =====================================================
# TESTE DAS JANELAS
# =====================================================
'''
for window in [12,24,36]:

    X,y,dates,seasons = build_xy(window)

    print()
    print("="*40)

    print(
        "WINDOW =",
        window
    )

    print(
        "X shape:",
        X.shape
    )

    print(
        "y shape:",
        y.shape
    )

    print(
        "Primeira amostra:"
    )

    print(
        X[0]
    )

    print(
        "Primeiro alvo:",
        y[0]
    )
'''
# =====================================================
# MODELO 1
# =====================================================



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
# JANELA 12 MESES
# =====================================================

X,y,dates,seasons = build_xy(12)

years = pd.to_datetime(
    dates
).year

train = years <= 2011

valid = (
    (years >= 2012)
    &
    (years <= 2021)
)

test = years >= 2022

X_train = X[train]
y_train = y[train]

X_valid = X[valid]
y_valid = y[valid]

X_test = X[test]
y_test = y[test]

dates_test = dates[test]
seasons_test = seasons[test]

print()
print("Treino:",len(y_train))
print("Valida:",len(y_valid))
print("Teste :",len(y_test))

# =====================================================
# PADRONIZAÇÃO
# =====================================================

scaler = StandardScaler()

X_train = scaler.fit_transform(
    X_train.reshape(-1,1)
).reshape(
    X_train.shape
)

X_valid = scaler.transform(
    X_valid.reshape(-1,1)
).reshape(
    X_valid.shape
)

X_test = scaler.transform(
    X_test.reshape(-1,1)
).reshape(
    X_test.shape
)

# =====================================================
# FORMATO LSTM
# =====================================================

X_train = X_train.reshape(
    X_train.shape[0],
    X_train.shape[1],
    1
)

X_valid = X_valid.reshape(
    X_valid.shape[0],
    X_valid.shape[1],
    1
)

X_test = X_test.reshape(
    X_test.shape[0],
    X_test.shape[1],
    1
)

# =====================================================
# REDE
# =====================================================

model = Sequential()

model.add(

    LSTM(
        8,
        input_shape=(
            12,
            1
        )
    )

)

model.add(
    Dense(1)
)

model.compile(

    optimizer='adam',
    loss='mse'

)

early_stop = EarlyStopping(

    monitor='val_loss',

    patience=30,

    restore_best_weights=True

)

# =====================================================
# TREINAMENTO
# =====================================================

history = model.fit(

    X_train,
    y_train,

    validation_data=(
        X_valid,
        y_valid
    ),

    epochs=500,

    batch_size=4,

    callbacks=[
        early_stop
    ],

    verbose=1

)

print()
print(
    "Epocas executadas:",
    len(history.history["loss"])
)

print(
    "Ultimo loss:",
    history.history["loss"][-1]
)

print(
    "Ultimo val_loss:",
    history.history["val_loss"][-1]
)

# =====================================================
# PREVISÃO
# =====================================================

pred = model.predict(
    X_test,
    verbose=0
).flatten()

# =====================================================
# CLIMATOLOGIA
# =====================================================

pred_clim = np.zeros_like(
    y_test
)

# =====================================================
# MÉTRICAS LSTM
# =====================================================

rmse = np.sqrt(
    mean_squared_error(
        y_test,
        pred
    )
)

mae = mean_absolute_error(
    y_test,
    pred
)

corr = np.corrcoef(
    y_test,
    pred
)[0,1]

if np.isnan(corr):
    corr = -999

nse_val = nse(
    y_test,
    pred
)

kge_val = kge(
    y_test,
    pred
)

print()
print("===== LSTM =====")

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
        y_test,
        pred_clim
    )
)

mae_clim = mean_absolute_error(
    y_test,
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
# SALVA RESULTADOS
# =====================================================

out = pd.DataFrame({

    "date":
        dates_test,

    "season":
        seasons_test,

    "obs":
        y_test,

    "pred":
        pred,

    "error":
        pred-y_test

})

print()
print(out.head(10))

out.to_csv(

    "previsoes_modelo1.csv",

    index=False

)

print()
print(
    "Arquivo salvo:"
)

print(
    "previsoes_modelo1.csv"
)
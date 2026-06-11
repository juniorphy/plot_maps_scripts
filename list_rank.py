import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def read_rain(fin):

    df = pd.read_csv(fin,
    sep=r"\s+", usecols=[0, 1, 2, 3],
    names=["ano", "mes", "dia", "prec"],
    header=None, na_values="nan"
    )
    
    df["date"] = pd.to_datetime(df.rename(columns={"ano": "year", "mes": "month", "dia": "day"})[["year", "month", "day"]])
    df.set_index("date", inplace=True)
    return df

def get_jan(df,name="Chuva Jan"):

       """
       Retorna apenas os dados de janeiro (todos os anos).
       """
       df_jan = df[df.index.month == 1].copy()

       
       df_jan = ( df_jan
       .groupby(df_jan.index.year)["prec"]
       .sum(min_count=1)
       .to_frame(name=name)
       )
       
       return df_jan  


def get_dj(df, name="Chuva Dez-Jan"):

       # Seleciona apenas dezembro e janeiro
       df_dj = df[df.index.month.isin([12, 1])].copy()

       # Cria o ano Dez–Jan (dezembro conta para o ano seguinte)
       df_dj["ano_dj"] = np.where(
       df_dj.index.month == 12,
       df_dj.index.year + 1,
       df_dj.index.year
       )

       # Soma dezembro + janeiro por ano DJ
       df_dezjan = (
       df_dj
       .groupby("ano_dj")["prec"]
       .sum(min_count=1)
       .to_frame(name=name)
       )
       return df_dezjan


fin = "pr_daily_funceme_obs_19730101_recente_thiessen_ceara.asc"

df = read_rain(fin)

df_dj = get_dj(df,name='Chuva Dez-Jan')

print(df_dj.sort_values('Chuva Dez-Jan', ascending=True).dropna())

df_jan = get_jan(df,name='jan')
print(df_jan.sort_values('jan', ascending=True).dropna())

exit()

# Seleciona apenas dezembro e janeiro



#df_dezjan = df[((df.index.month == 12) & (df.index.day >= 1 ) & (df.index.year == 1974)) | ((df.index.month == 1 ) & (df.index.day <= 27 ))]

df_2 = df_dezjan.groupby(df_dezjan.index.year)['prec'].sum(min_count=1).to_frame(name='Chuva dez/jan')
df_2.index.name = None
df_2 = df_2.dropna()

print(df_2.sort_values("Chuva dez/jan", ascending=True))


df_2 = df_jan.groupby(df_jan.index.year)['prec'].sum(min_count=1).to_frame(name='Chuva 1-27jan')
df_2.index.name = None

print(df_2.sort_values("Chuva 1-27jan", ascending=True))



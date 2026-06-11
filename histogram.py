import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as stats
import pandas as pd
# Definição da média e desvio padrão dos 30 anos de dados
media_30_anos = 518.5
desvio_30_anos = 182.8

fma = pd.read_csv('fma-8110.csv' )
print(fma['rain'].values)
# Gerando 30 valores de precipitação baseados na média e desvio padrão fornecidos
#np.random.seed(42)
dados_30_anos = np.random.normal(loc=media_30_anos, scale=desvio_30_anos, size=30)
dados_30_anos = fma['rain'].values

# Gerando uma nova distribuição normal baseada na média e desvio padrão dos dados
x_novo = np.linspace(media_30_anos - 3.5 * desvio_30_anos, media_30_anos + 3.5 * desvio_30_anos, 860)
pdf_novo = stats.norm.pdf(x_novo, media_30_anos, desvio_30_anos) * 10  # Ajustando para maior densidade

# Calculando os tercis com base na distribuição
tercil_1_novo = stats.norm.ppf(1/3, loc=media_30_anos, scale=desvio_30_anos)
tercil_2_novo = stats.norm.ppf(2/3, loc=media_30_anos, scale=desvio_30_anos)
print(tercil_1_novo, tercil_2_novo)
# Criando o gráfico
plt.figure(figsize=(8, 6))
plt.plot(x_novo, pdf_novo, color="black", linewidth=2.2)

# Linhas dos tercis 439.7630496887904 597.2369503112096
plt.axvline(tercil_1_novo, color="red", linestyle="--", label="1º Tercil (33%) - 439.4 mm")
plt.axvline(tercil_2_novo, color="blue", linestyle="--", label="2º Tercil (66%) - 597.6 mm")

# Colorindo as áreas conforme solicitado
plt.fill_between(x_novo, pdf_novo, where=(x_novo <= tercil_1_novo), color="red", alpha=0.5, label="Abaixo da Cat Normal")
plt.fill_between(x_novo, pdf_novo, where=((x_novo > tercil_1_novo) & (x_novo <= tercil_2_novo)), color="lightgreen", alpha=0.5, label="Cat Normal")
plt.fill_between(x_novo, pdf_novo, where=(x_novo > tercil_2_novo), color="blue", alpha=0.5, label="Acima da Cat Normal")

# Adicionando pontos representando os valores observados ao longo de 30 anos
plt.scatter(dados_30_anos, np.zeros_like(dados_30_anos) + 0.0005, color="black", alpha=0.8, s=30, label="Valores Observados (30 anos - 1981:2010)")

# Ajustando a posição da legenda para não sobrepor o gráfico
plt.xlabel("Precipitação (mm)")
plt.ylabel("Densidade de Probabilidade Ajustada")
plt.title("Distribuição Normal da Chuva no Ceará - FMA")
plt.legend(loc="upper left", fontsize=9)  # Movendo a legenda para fora do gráfico
plt.grid()

# Exibindo a figura
plt.show()



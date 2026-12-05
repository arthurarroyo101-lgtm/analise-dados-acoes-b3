# ==============================================================
# PROJETO DE ANALISE DE QUALIDADE DE DADOS - MERCADO FINANCEIRO B3
# Autor: Arthur Arroyo Cabral
#
# Objetivo:
# Diagnostico estatistico inicial do dataset dados_acoes_b3.csv
# (precos de fechamento de PETR4, VALE3, ITUB4 e BOVA11):
# media, mediana, desvio padrao, histogramas, boxplot,
# diagramas de dispersao e correlacao de Pearson.
#
# O arquivo dados_acoes_b3.csv deve estar na mesma pasta do script.
# Bibliotecas: pip install pandas numpy matplotlib seaborn
# ==============================================================

import os
import textwrap
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_pdf import PdfPages

# --------------------------------------------------------------
# 1. CONFIGURACAO (valores definidos direto no codigo)
# --------------------------------------------------------------
PASTA = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_CSV = os.path.join(PASTA, "dados_acoes_b3.csv")
ARQUIVO_PDF = os.path.join(PASTA, "relatorio_qualidade_dados_b3.pdf")
sns.set_theme(style="whitegrid")


# --------------------------------------------------------------
# 2. LEITURA DO DATASET E CALCULO DOS RETORNOS
# --------------------------------------------------------------
def ler_dados():
    """Le o CSV de precos."""
    return pd.read_csv(ARQUIVO_CSV, index_col="Data", parse_dates=True)


def calcular_retornos(precos):
    """Retorno diario (%) = variacao percentual entre dois pregoes."""
    return (precos.pct_change() * 100).dropna()


# --------------------------------------------------------------
# 3. ANALISE DESCRITIVA AUTOMATIZADA
# --------------------------------------------------------------
def calcular_estatisticas(df):
    """Calcula media, mediana e desvio padrao de todas as colunas numericas."""
    num = df.select_dtypes(include=np.number)  # somente colunas numericas
    return pd.DataFrame({
        "Media (%)": num.mean(),            # calculando a media
        "Mediana (%)": num.median(),        # calculando a mediana
        "Desvio padrao (%)": num.std(),     # calculando o desvio padrao
    })


# --------------------------------------------------------------
# 4. OUTLIERS (mesma regra do boxplot: 1,5 x IQR)
# --------------------------------------------------------------
def contar_outliers(retornos):
    """Quantidade de valores fora dos limites do boxplot, por ativo."""
    q1, q3 = retornos.quantile(0.25), retornos.quantile(0.75)
    iqr = q3 - q1
    fora = (retornos < q1 - 1.5 * iqr) | (retornos > q3 + 1.5 * iqr)
    return fora.sum()


# --------------------------------------------------------------
# 5. CORRELACAO DE PEARSON
# --------------------------------------------------------------
def interpretar_correlacao(valor):
    """Classifica a forca da correlacao pelo valor absoluto."""
    r = abs(valor)
    forca = "fraca" if r < 0.30 else "moderada" if r < 0.70 else "forte"
    return f"{forca} e {'positiva' if valor >= 0 else 'negativa'}"


def pares_de_ativos(colunas):
    return [(colunas[i], colunas[j])
            for i in range(len(colunas)) for j in range(i + 1, len(colunas))]


# --------------------------------------------------------------
# 6. RELATORIO PDF (2 PAGINAS)
# --------------------------------------------------------------
def pagina_graficos(retornos, correlacoes):
    """Pagina 1: histogramas, boxplot e diagramas de dispersao."""
    fig = plt.figure(figsize=(8.27, 11.69))
    grade = fig.add_gridspec(5, 6, hspace=0.65, wspace=1.0,
                             left=0.08, right=0.97, top=0.94, bottom=0.04)
    fig.suptitle("Relatorio de Diagnostico - Retornos diarios (B3)",
                 fontsize=12, fontweight="bold")
    cores = sns.color_palette("deep", len(retornos.columns))

    # Histogramas (2 x 2)
    for k, ativo in enumerate(retornos.columns):
        ax = fig.add_subplot(grade[k // 2, (k % 2) * 3:(k % 2) * 3 + 3])
        sns.histplot(retornos[ativo], kde=True, bins=30, color=cores[k], ax=ax)
        ax.set_title(f"Histograma - {ativo}", fontsize=8)
        ax.set_xlabel("Retorno diario (%)", fontsize=7)
        ax.set_ylabel("Frequencia", fontsize=7)
        ax.tick_params(labelsize=7)

    # Boxplot (ocupa a linha inteira)
    ax = fig.add_subplot(grade[2, :])
    sns.boxplot(data=retornos, ax=ax, fliersize=3)
    ax.set_title("Boxplot dos retornos diarios", fontsize=8)
    ax.set_ylabel("Retorno diario (%)", fontsize=7)
    ax.tick_params(labelsize=7)

    # Diagramas de dispersao (6 pares)
    for k, (x, y) in enumerate(pares_de_ativos(list(retornos.columns))):
        ax = fig.add_subplot(grade[3 + k // 3, (k % 3) * 2:(k % 3) * 2 + 2])
        sns.scatterplot(x=retornos[x], y=retornos[y], alpha=0.5, s=12, ax=ax)
        ax.set_title(f"{x} x {y}\nr = {correlacoes.loc[x, y]:.3f}", fontsize=7)
        ax.set_xlabel(f"{x} (%)", fontsize=6)
        ax.set_ylabel(f"{y} (%)", fontsize=6)
        ax.tick_params(labelsize=6)
    return fig


def pagina_interpretacao(retornos, estatisticas, outliers, correlacoes):
    """Pagina 2: tabela de medidas e interpretacao dos resultados."""
    fig = plt.figure(figsize=(8.27, 11.69))
    ax = fig.add_axes([0.07, 0.03, 0.86, 0.93])
    ax.axis("off")
    ativos = list(retornos.columns)

    # Tabela de medidas de sintese
    ax.text(0, 1.0, "MEDIDAS DE SINTESE DOS RETORNOS DIARIOS", fontsize=10,
            fontweight="bold", va="top", transform=ax.transAxes)
    tab = estatisticas.apply(lambda c: c.map(lambda v: f"{v:.3f}"))
    tabela = ax.table(cellText=tab.values, rowLabels=[a.replace(".SA", "") for a in tab.index],
                      colLabels=list(tab.columns),
                      bbox=[0.18, 0.89, 0.82, 0.09], cellLoc="center")
    tabela.auto_set_font_size(False)
    tabela.set_fontsize(8)

    # Valores usados na interpretacao
    linhas_out = [f"- {a}: {outliers[a]} outliers; retornos entre "
                  f"{retornos[a].min():.2f}% e {retornos[a].max():.2f}%."
                  for a in ativos]
    pares = pares_de_ativos(ativos)
    linhas_corr = [f"- {a} x {b}: r = {correlacoes.loc[a, b]:.3f} "
                   f"({interpretar_correlacao(correlacoes.loc[a, b])})"
                   for a, b in pares]
    r_forte = correlacoes.loc["ITUB4.SA", "BOVA11.SA"]

    texto = [
        ("INTERPRETACAO DOS RESULTADOS", "t"),
        ("1. Os retornos seguem uma distribuicao normal?", "h"),
        ("Os histogramas de PETR4, ITUB4 e BOVA11 tem forma de sino centrada "
         "perto de zero, com media e mediana proximas, o que sugere "
         "distribuicao aproximadamente simetrica. VALE3 e mais irregular. "
         "Nos quatro ativos ha valores isolados nas extremidades (caudas), "
         "principalmente em ITUB4 e BOVA11. Portanto, os retornos se aproximam "
         "de uma distribuicao normal na regiao central, mas nao se ajustam a "
         "ela perfeitamente nos extremos. Observacao: o histograma sozinho nao "
         "comprova normalidade.", "p"),
        ("2. Existem outliers que afetariam um modelo de IA?", "h"),
    ] + [(l, "p") for l in linhas_out] + [
        ("Sim. O boxplot mostra pontos alem dos limites em todos os ativos, e "
         "os mais extremos (ITUB4 e BOVA11, proximos de -14%) sao muito "
         "maiores que o desvio padrao de cerca de 2%. Poucos valores assim "
         "elevam o desvio padrao e podem distorcer o treino de um modelo "
         "sensivel a escala. Como podem ser movimentos reais de mercado, devem "
         "ser investigados e tratados (ex.: escala robusta), nao apenas "
         "removidos.", "p"),
        ("3. Qual a forca da correlacao encontrada?", "h"),
    ] + [(l, "p") for l in linhas_corr] + [
        (f"A unica correlacao forte e ITUB4 x BOVA11 (r = {r_forte:.3f}); "
         "PETR4 x VALE3 e praticamente nula. As demais sao fracas ou "
         "moderadas.", "p"),
        ("4. Conclusao: viabilidade dos dados para um modelo de IA", "h"),
        ("Os dados permitem uma analise exploratoria e um modelo inicial, mas "
         "com cuidados: (i) os outliers podem enganar o treino se nao forem "
         "tratados; (ii) a distribuicao nao e exatamente normal, entao "
         "tecnicas que supoem normalidade devem ser usadas com cautela; "
         "(iii) ITUB4 e BOVA11 sao muito correlacionados, trazendo "
         "informacao parecida; (iv) o periodo e de apenas um ano. Na "
         "divisao treino e teste, deve-se respeitar a ordem cronologica.",
         "p"),
    ]

    y = 0.86
    for conteudo, tipo in texto:
        if tipo == "t":
            ax.text(0, y, conteudo, fontsize=11, fontweight="bold",
                    va="top", transform=ax.transAxes)
            y -= 0.030
        elif tipo == "h":
            y -= 0.006
            ax.text(0, y, conteudo, fontsize=9, fontweight="bold",
                    va="top", transform=ax.transAxes)
            y -= 0.021
        else:
            for l in textwrap.wrap(conteudo, 116):
                ax.text(0, y, l, fontsize=8.3, va="top",
                        transform=ax.transAxes)
                y -= 0.0165
    return fig


def gerar_relatorio(retornos, estatisticas, outliers, correlacoes):
    with PdfPages(ARQUIVO_PDF) as pdf:
        for fig in (pagina_graficos(retornos, correlacoes),
                    pagina_interpretacao(retornos, estatisticas, outliers,
                                         correlacoes)):
            pdf.savefig(fig)
            plt.close(fig)


# --------------------------------------------------------------
# 7. EXECUCAO PRINCIPAL
# --------------------------------------------------------------
if __name__ == "__main__":
    precos = ler_dados()
    retornos = calcular_retornos(precos)

    estatisticas = calcular_estatisticas(retornos)
    print("MEDIDAS DE SINTESE")
    print(estatisticas.round(4))

    correlacoes = retornos.corr(method="pearson")
    print("\nCORRELACAO DE PEARSON")
    print(correlacoes.round(3))

    outliers = contar_outliers(retornos)
    gerar_relatorio(retornos, estatisticas, outliers, correlacoes)
    print(f"\nRelatorio salvo em: {ARQUIVO_PDF}")

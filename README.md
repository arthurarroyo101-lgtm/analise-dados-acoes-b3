# Análise de Qualidade de Dados – Ativos da B3

Diagnóstico estatístico inicial de retornos diários de quatro ativos negociados na B3, feito em Python como atividade acadêmica (AED). O projeto aplica análise exploratória, dispersão e correlação para avaliar se os dados estão adequados para alimentar um modelo de IA.

![Resumo dos graficos da analise](grafico_resumo.png)

**Ativos analisados:** PETR4, VALE3, ITUB4 e BOVA11 (ETF do Ibovespa).
**Período:** 04/12/2025 a 04/12/2026 (248 pregões, 247 retornos diários).
**Fonte dos dados:** preços de fechamento ajustados obtidos pelo Yahoo Finance e salvos em `dados_acoes_b3.csv`.

## O que o projeto faz

- Calcula **média, mediana e desvio padrão** de todas as colunas numéricas (função `calcular_estatisticas`).
- Gera **histogramas** para observar a forma da distribuição dos retornos.
- Gera **boxplots** para identificar valores discrepantes (outliers).
- Gera **diagramas de dispersão** entre os pares de ativos e calcula o **coeficiente de correlação de Pearson**.
- Produz um **relatório PDF de 2 páginas** com os gráficos e a interpretação dos resultados.

## Principais resultados

| Ativo | Média (%) | Mediana (%) | Desvio padrão (%) |
|---|---|---|---|
| PETR4 | 0,159 | 0,316 | 2,019 |
| VALE3 | -0,035 | 0,104 | 1,870 |
| ITUB4 | 0,040 | 0,125 | 2,006 |
| BOVA11 | 0,030 | -0,028 | 1,663 |

- **Distribuição:** os retornos têm forma de sino na região central, mas apresentam caudas com valores extremos, principalmente em ITUB4 e BOVA11.
- **Outliers:** presentes em todos os ativos; os mais extremos chegam a cerca de -14% em um único dia e podem distorcer o treino de um modelo sensível à escala.
- **Correlação:** a única correlação forte é ITUB4 × BOVA11 (r = 0,888). PETR4 × VALE3 é praticamente nula (r = -0,002).
- **Conclusão:** os dados servem para uma análise exploratória e um modelo inicial, desde que os outliers sejam tratados, a redundância entre ITUB4 e BOVA11 seja considerada e a divisão treino/teste respeite a ordem cronológica.

O relatório completo está em [`relatorio_qualidade_dados_b3.pdf`](relatorio_qualidade_dados_b3.pdf).

## Como executar

```bash
pip install -r requirements.txt
python analise_qualidade_dados_b3.py
```

O script lê `dados_acoes_b3.csv` (que deve estar na mesma pasta), imprime as estatísticas e a matriz de correlação no terminal e gera o arquivo `relatorio_qualidade_dados_b3.pdf`.

## Estrutura

```
.
├── analise_qualidade_dados_b3.py     # código-fonte comentado
├── dados_acoes_b3.csv                # dataset (preços de fechamento ajustados)
├── relatorio_qualidade_dados_b3.pdf  # relatório de diagnóstico
├── grafico_resumo.png                # imagem de apresentação (README)
├── requirements.txt                  # dependências
└── README.md
```

## Tecnologias

Python, pandas, NumPy, Matplotlib e Seaborn.

## Aviso

Projeto com finalidade educacional. Correlação não implica causalidade, e nada aqui constitui recomendação de investimento.

## Autor

Arthur Arroyo Cabral

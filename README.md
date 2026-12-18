<img width="1077" height="632" alt="Captura de tela 2026-12-18 175704" src="https://github.com/user-attachments/assets/140e8040-6b0f-4707-aa1c-26d893512e2a" />
# ✈️ Data Pilot — Análise Inteligente de Dados com IA

Aplicação em Python com **Streamlit** desenvolvida para o desafio da DIO (*Data Pilot - Análise Inteligente de Dados com Agentes de IA*). O projeto combina um painel interativo de vendas com um agente de IA via **OpenRouter** usando *Function Calling*.

A regra principal do projeto é simples: **o Python calcula todas as métricas e a IA apenas interpreta e explica**, garantindo respostas precisas sem inventar números.

## 📊 Funcionalidades

* **Painel de Vendas:** cards com receita total, total de pedidos concluídos, ticket médio, clientes únicos e taxa de cancelamento, além de filtro por categoria.
* **Gráficos Interativos (Plotly):** receita mensal, receita por categoria e o gráfico extra **Top 5 Cidades em Faturamento**.
* **Chat com Agente de IA:** interface conversacional onde o modelo decide qual função chamar (`obter_metricas_gerais`, `obter_vendas_por_categoria`, `obter_receita_mensal` ou `obter_top_cidades_vendas`) para responder em português com base nos dados reais.

## 🛠️ Tecnologias Utilizadas

* Python
* Streamlit
* Pandas
* Plotly
* OpenRouter API (`meta-llama/llama-3.3-70b-instruct:free`)
* python-dotenv

## ⚙️ Como instalar e rodar localmente

1. Clone o repositório:
   ```bash
   git clone [https://github.com/RicardoFai/data-pilot-vendas.git](https://github.com/RicardoFai/data-pilot-vendas.git)
   cd data-pilot-vendas

<img width="1077" height="632" alt="Captura de tela 2026-12-18 175704" src="https://github.com/user-attachments/assets/765ce8f2-6001-4cdb-9b86-5aedd2edc319" />
<img width="1086" height="638" alt="Captura de tela 2026-12-18 175751" src="https://github.com/user-attachments/assets/31dd217a-4a2a-4e90-8bac-8637b26fc7d1" />
<img width="1366" height="768" alt="Captura de tela 2026-12-18 175733" src="https://github.com/user-attachments/assets/5c27b88f-dddc-4c2f-8da6-3e55f6def96f" />

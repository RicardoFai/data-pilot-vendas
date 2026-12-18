import streamlit as st
import pandas as pd
import plotly.express as px
from data_processing import load_and_clean_data
from metrics import get_metrics_summary, get_sales_by_category, get_monthly_sales, get_top_cities
from agent import perguntar_agente

st.set_page_config(page_title="Data Pilot - Painel Inteligente de Vendas", layout="wide")

st.title("✈️ Data Pilot — Análise Inteligente de Dados com IA")
st.caption("Desafio DIO: Painel de Vendas em Python integrado a Agente de IA via OpenRouter")

# Carregar dados
@st.cache_data
def carregar_dados():
    return load_and_clean_data("sales.csv")

try:
    df = carregar_dados()
except Exception as e:
    st.error(f"Erro ao carregar o arquivo 'sales.csv': {e}")
    st.info("Certifique-se de que o arquivo 'sales.csv' está na raiz do projeto.")
    st.stop()

# Menu lateral de filtros
st.sidebar.header("Filtros Globais")
categorias_disponiveis = ["Todas"] + sorted(list(df['categoria'].dropna().unique())) if 'categoria' in df.columns else ["Todas"]
categoria_selecionada = st.sidebar.selectbox("Filtrar por Categoria", categorias_disponiveis)

df_filtrado = df if categoria_selecionada == "Todas" else df[df['categoria'] == categoria_selecionada]

# Abas Principais (conforme o requisito: Painel e Chat)
tab_dashboard, tab_chat = st.tabs(["📊 Painel de Vendas", "💬 Conversar com Agente IA"])

# --- ABA 1: PAINEL DE VENDAS ---
with tab_dashboard:
    st.subheader("Métricas de Negócio (Pedidos Concluídos)")
    
    metrics = get_metrics_summary(df_filtrado)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Receita Total", f"R$ {metrics['receita_total']:,.2f}")
    col2.metric("Total de Pedidos", f"{metrics['total_pedidos']:,}")
    col3.metric("Ticket Médio", f"R$ {metrics['ticket_medio']:,.2f}")
    col4.metric("Clientes Únicos", f"{metrics['clientes_unicos']:,}")
    col5.metric("Taxa de Cancelamento", f"{metrics['taxa_cancelamento_pct']:.2f}%")
    
    st.divider()
    
    col_graf1, col_graf2 = st.columns(2)
    
    with col_graf1:
        st.write("📈 **Receita Mensal (Faturamento)**")
        df_mensal = pd.DataFrame(get_monthly_sales(df_filtrado))
        if not df_mensal.empty and 'mes' in df_mensal.columns:
            fig_mes = px.line(df_mensal, x="mes", y="receita", text="receita", markers=True,
                              labels={"mes": "Mês", "receita": "Faturamento (R$)"})
            fig_mes.update_traces(textposition="top center")
            st.plotly_chart(fig_mes, use_container_width=True)
        else:
            st.info("Dados temporais não disponíveis.")

    with col_graf2:
        st.write("🍕 **Receita por Categoria**")
        df_cat = pd.DataFrame(get_sales_by_category(df_filtrado))
        if not df_cat.empty and 'categoria' in df_cat.columns:
            fig_cat = px.pie(df_cat, names="categoria", values="receita", hole=0.4)
            st.plotly_chart(fig_cat, use_container_width=True)
        else:
            st.info("Dados de categoria não disponíveis.")

    # Melhoria: Top 5 Cidades
    if 'cidade' in df.columns:
        st.subheader("📍 Top 5 Cidades em Faturamento")
        top_cidades = pd.DataFrame(get_top_cities(df_filtrado))
        if not top_cidades.empty:
            fig_cidade = px.bar(top_cidades, x="receita", y="cidade", orientation='h',
                                labels={"receita": "Receita (R$)", "cidade": "Cidade"},
                                color="receita", color_continuous_scale="Viridis")
            fig_cidade.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig_cidade, use_container_width=True)

# --- ABA 2: CONVERSA COM AGENTE IA ---
with tab_chat:
    st.subheader("💬 Converse com o Data Pilot")
    st.caption("Pergunte sobre faturamento, pedidos, ticket médio ou melhores categorias e cidades.")

    if "mensagens" not in st.session_state:
        st.session_state.mensagens = []

    # Exibir histórico do chat
    for msg in st.session_state.mensagens:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Entrada do usuário
    if prompt := st.chat_input("Ex: Qual foi o faturamento total e o ticket médio?"):
        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state.mensagens.append({"role": "user", "content": prompt})

        with st.chat_message("assistant"):
            with st.spinner("Analisando dados com o Agente..."):
                resposta = perguntar_agente(prompt, st.session_state.mensagens[:-1], df)
                st.markdown(resposta)
        st.session_state.mensagens.append({"role": "assistant", "content": resposta})
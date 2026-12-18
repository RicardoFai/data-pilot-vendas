import pandas as pd

def get_metrics_summary(df):
    """
    Calcula as métricas globais sobre pedidos concluídos.
    """
    # Filtrar apenas pedidos concluídos/entregues (ajuste conforme os status reais do seu CSV)
    df_concluidos = df[df['status'].isin(['concluido', 'entregue', 'pago', 'completed'])]
    
    receita_total = float(df_concluidos['receita'].sum())
    total_pedidos = int(df_concluidos['id_pedido'].nunique()) if 'id_pedido' in df.columns else len(df_concluidos)
    ticket_medio = receita_total / total_pedidos if total_pedidos > 0 else 0.0
    clientes_unicos = int(df_concluidos['id_cliente'].nunique()) if 'id_cliente' in df.columns else 0
    
    # Taxa de cancelamento
    total_geral = df['id_pedido'].nunique() if 'id_pedido' in df.columns else len(df)
    cancelados = df[df['status'].isin(['cancelado', 'canceled'])]
    total_cancelados = cancelados['id_pedido'].nunique() if 'id_pedido' in df.columns else len(cancelados)
    taxa_cancelamento = (total_cancelados / total_geral * 100) if total_geral > 0 else 0.0

    return {
        "receita_total": receita_total,
        "total_pedidos": total_pedidos,
        "ticket_medio": ticket_medio,
        "clientes_unicos": clientes_unicos,
        "taxa_cancelamento_pct": taxa_cancelamento
    }

def get_sales_by_category(df):
    """Retorna receita e pedidos por categoria."""
    df_concluidos = df[df['status'].isin(['concluido', 'entregue', 'pago', 'completed'])]
    if 'categoria' not in df_concluidos.columns:
        return {"erro": "Coluna 'categoria' não encontrada nos dados"}
    
    summary = df_concluidos.groupby('categoria').agg(
        receita=('receita', 'sum'),
        pedidos=('id_pedido', 'nunique')
    ).reset_index()
    return summary.to_dict(orient='records')

def get_monthly_sales(df):
    """Retorna receita mensal para gráficos temporais."""
    df_concluidos = df[df['status'].isin(['concluido', 'entregue', 'pago', 'completed'])].copy()
    df_concluidos['mes'] = df_concluidos['data'].dt.to_period('M').astype(str)
    
    summary = df_concluidos.groupby('mes').agg(
        receita=('receita', 'sum'),
        pedidos=('id_pedido', 'nunique')
    ).reset_index().sort_values('mes')
    return summary.to_dict(orient='records')

# MELHORIA (Ideia para Evoluir): Top 5 Cidades que mais vendem
def get_top_cities(df, top_n=5):
    df_concluidos = df[df['status'].isin(['concluido', 'entregue', 'pago', 'completed'])]
    if 'cidade' not in df_concluidos.columns:
        return []
    top = df_concluidos.groupby('cidade')['receita'].sum().reset_index()
    top = top.sort_values(by='receita', ascending=False).head(top_n)
    return top.to_dict(orient='records')
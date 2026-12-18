import pandas as pd

def load_and_clean_data(filepath="sales.csv"):
    """
    Carrega, limpa e padroniza os dados de vendas.
    """
    try:
        # Lê com separador ';' e vírgula como decimal
        df = pd.read_csv(filepath, sep=";", decimal=",")
    except Exception as e:
        print(f"Erro ao ler arquivo: {e}")
        # fallback caso use ',' como separador
        df = pd.read_csv(filepath, sep=",")

    # Converter datas para datetime
    if 'data' in df.columns:
        df['data'] = pd.to_datetime(df['data'], errors='coerce')
    elif 'data_pedido' in df.columns:
        df['data'] = pd.to_datetime(df['data_pedido'], errors='coerce')

    # Padronizar status (ex: tudo minúsculo ou capitalizado, sem espaços extras)
    if 'status' in df.columns:
        df['status'] = df['status'].astype(str).str.strip().str.lower()

    # Remover duplicados
    df = df.drop_duplicates()

    # Criar coluna de receita (se não existir, ex: quantidade * preco_unitario)
    if 'receita' not in df.columns:
        if 'quantidade' in df.columns and 'preco_unitario' in df.columns:
            df['receita'] = df['quantidade'] * df['preco_unitario']
        elif 'valor_total' in df.columns:
            df['receita'] = df['valor_total']
        else:
            df['receita'] = 0.0
            
    # Garantir valores numéricos
    df['receita'] = pd.to_numeric(df['receita'], errors='coerce').fillna(0.0)
    
    return df
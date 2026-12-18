import os
import json
import requests
import urllib3
from dotenv import load_dotenv
from metrics import get_metrics_summary, get_sales_by_category, get_monthly_sales, get_top_cities

# Silencia o aviso de SSL ao usar verify=False
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# Definição das ferramentas (tools) para o modelo
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "obter_metricas_gerais",
            "description": "Retorna o resumo das métricas gerais de vendas: receita total, quantidade de pedidos, ticket médio, clientes únicos e taxa de cancelamento.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "obter_vendas_por_categoria",
            "description": "Retorna a receita e quantidade de pedidos agrupados por categoria de produto.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "obter_receita_mensal",
            "description": "Retorna a receita e pedidos faturados por mês ao longo do tempo.",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "obter_top_cidades_vendas",
            "description": "Retorna as top 5 cidades com maior faturamento em vendas.",
            "parameters": {"type": "object", "properties": {}}
        }
    }
]

def executar_ferramenta(nome_funcao, df):
    """Executa a função Python correspondente chamada pelo modelo."""
    if nome_funcao == "obter_metricas_gerais":
        return json.dumps(get_metrics_summary(df))
    elif nome_funcao == "obter_vendas_por_categoria":
        return json.dumps(get_sales_by_category(df))
    elif nome_funcao == "obter_receita_mensal":
        return json.dumps(get_monthly_sales(df))
    elif nome_funcao == "obter_top_cidades_vendas":
        return json.dumps(get_top_cities(df))
    return json.dumps({"erro": "Ferramenta não encontrada"})

def perguntar_agente(pergunta, historico_mensagens, df):
    """Envia a pergunta do usuário para o OpenRouter com Function Calling."""
    if not OPENROUTER_API_KEY:
        return "Erro: Chave OPENROUTER_API_KEY não configurada no arquivo .env."

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8501",
        "X-Title": "Data Pilot Sales Assistant"
    }

    system_prompt = (
        "Você é o Data Pilot, um Agente de IA especialista em análise de dados de vendas.\n"
        "Regra Fundamental: Você SEMPRE consulta os dados reais através das ferramentas fornecidas.\n"
        "NUNCA invente números ou dados. Se não souber ou a ferramenta não retornar, diga que não possui essa informação.\n"
        "Responda em português de forma clara, amigável e profissional."
    )

    mensagens = (
        [{"role": "system", "content": system_prompt}]
        + historico_mensagens
        + [{"role": "user", "content": pergunta}]
    )

    payload = {
        "model": "openrouter/free",
        "messages": mensagens,
        "tools": TOOLS,
        "tool_choice": "auto"
    }

    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=payload, verify=False)
        res_data = response.json()

        # Mostra o erro real se a API não retornar 'choices'
        if "choices" not in res_data:
            return f"Erro retornado pelo OpenRouter: {res_data.get('error', res_data)}"

        message = res_data["choices"][0]["message"]

        # Verifica se o modelo solicitou chamada de função (Tool Call)
        if "tool_calls" in message and message["tool_calls"]:
            tool_call = message["tool_calls"][0]
            func_name = tool_call["function"]["name"]

            # Executa a função localmente com os dados reais
            resultado_dados = executar_ferramenta(func_name, df)

            # Envia o resultado de volta para o modelo formular a resposta final
            mensagens.append(message)
            mensagens.append({
                "role": "tool",
                "tool_call_id": tool_call["id"],
                "name": func_name,
                "content": resultado_dados
            })

            payload_final = {
                "model": payload["model"],
                "messages": mensagens
            }

            response_final = requests.post(OPENROUTER_URL, headers=headers, json=payload_final, verify=False)
            res_data_final = response_final.json()

            if "choices" not in res_data_final:
                return f"Erro retornado pelo OpenRouter: {res_data_final.get('error', res_data_final)}"

            return res_data_final["choices"][0]["message"]["content"]

        return message["content"]

    except Exception as e:
        return f"Ocorreu um erro ao consultar o agente: {e}"
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from services.financeiro import *

st.title("Meu Financeiro")
st.write("Bem-Vindo ao meu controle financeiro")

with st.form("form_movimentacao", clear_on_submit=True): # após cadastrar a parte de add movimentações é restaurada 

    st.subheader ("Nova Movimentação") #cria o titulo da nova seção 

    descricao = st.text_input ("Descrição da movimentação", key="descricao")

    opc = ["RECEITA", "DESPESA"]
    tipo = st.selectbox ("Tipo", opc, key="tipo")

    opc_categoria = ["TRABALHO", "CASA", "TRANSPORTE", "LAZER", "DÍZIMOS"]
    categoria = st.selectbox ("Categoria", opc_categoria, key="categoria")

    data = st.date_input ("Data", key="data")

    valor = st.number_input ("Valor", min_value = 0.01, step = 0.01, key="valor")

    enviar = st.form_submit_button ("Cadastrar movimentação")

if enviar ==  True:
    cadastrar_movimentacoes(movimentacoes,descricao,tipo,categoria,data,valor)
    st.success ("Movimentação cadastrada com sucesso!")

saldo_disponivel, total_despesa, total_receita = calcular_saldo(movimentacoes)

st.subheader("Visão geral")

st.metric(
    label="Saldo atual",
    value = f"R$ {saldo_disponivel:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    # a virgula depois dos dois pontos é para separar a casa dos milhares
    # e o replace é para substituir a , pelo . 
    # pq o python vem no padrão americano ai precisa converter
)

coluna1, coluna2 = st.columns(2)

with coluna1:
    st.metric(
        label = "Receitas",
        value = f"R$ {total_receita:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    )

with coluna2:
    st.metric (
        label = "Despesas",
        value = f"R$ {total_despesa:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    )

movimentacoes_filtradas = movimentacoes.copy()

filtro_tipo = st.sidebar.selectbox(
    "Filtrar por tipo",
    ["TODOS", "RECEITA", "DESPESA"]
)

filtro_categoria = st.sidebar.selectbox(
    "Filtrar por categoria",
    ["TODOS", "TRABALHO", "CASA", "TRANSPORTE", "LAZER", "DÍZIMOS"]
)

filtro_periodo = st.sidebar.selectbox(
    "Filtrar por período",
    ["TODOS", "ESTE MÊS", "ESTA SEMANA", "PERSONALIZADO"]
)

if filtro_tipo != "TODOS":
    movimentacoes_filtradas = [
        i for i in movimentacoes_filtradas
        if  i["tipo"] == filtro_tipo
    ]

if filtro_categoria != "TODOS":
    movimentacoes_filtradas = [
        i for i in movimentacoes_filtradas
        if i["categoria"] == filtro_categoria
    ]

if filtro_periodo == "ESTE MÊS":
    hoje = datetime.now() # guarda a data atual

    movimentacoes_filtradas = [
        i for i in movimentacoes_filtradas
        if i["data"].month == hoje.month and i["data"].year == hoje.year
    ]

if filtro_periodo == "ESTA SEMANA":
    hoje = datetime.now()
    inicio_semana = hoje - timedelta(days=hoje.weekday())

    movimentacoes_filtradas = [
        i for i in movimentacoes_filtradas
        if i["data"] >= inicio_semana and i["data"] <= hoje
    ]

if filtro_periodo == "PERSONALIZADO":
    # permitem selecionar datas no calendario
    data_inicial = st.sidebar.date_input("Data inicial")
    data_final = st.sidebar.date_input("Data final")

    if data_inicial > data_final:
        st.error ("A data inicial não pode ser posterior à data final.")

    else:
        # datetime.combine() -> converte date para datetime
        # datetime.min.time() -> define o inicio do dia 
        # datetime.max.time() -> define o final do dia
        inicio = datetime.combine(data_inicial, datetime.min.time())
        fim = datetime.combine(data_final, datetime.max.time())

        movimentacoes_filtradas = [
            i for i in movimentacoes_filtradas
            if i["data"] >= inicio and i["data"] <= fim
        ]

st.subheader ("Histórico de movimentações")

if movimentacoes_filtradas:
    df = pd.DataFrame(movimentacoes_filtradas) # transforma o dicionario em uma tabela
    df = df [["descricao", "tipo", "categoria", "data", "valor"]] # seleciona as colunas
    
    df = df.rename (columns ={ #altera os nomes das colunas 
            "descricao": "Descrição",
            "tipo": "Tipo",
            "categoria": "Categoria",
            "data": "Data",
            "valor": "Valor"
        })
    
    df = df.style.format ({ # formata os valores desejados 
        "Valor": lambda valor: f"R$ {valor:,.2f}".replace(",", "x").replace(".", ",").replace("x", "."),
        "Data": lambda data: data.strftime ("%d/%m/%Y")
    })

    st.dataframe(df) # exibe a tabela no navegador
else: 
    st.info("Nenhuma movimentação cadastrada ainda. ")

if movimentacoes_filtradas:
    movimentacoes_categoria = pd.DataFrame(movimentacoes_filtradas)
    movimentacoes_categoria = movimentacoes_categoria [["categoria", "valor", "tipo"]]
    movimentacoes_categoria = movimentacoes_categoria [
        movimentacoes_categoria["tipo"] == "DESPESA"
    ]

    # groupby() agrupa as linhas que tem a mesma categoria
    # ["valor"] seleciona a coluna dos valore
    # sum() soma os valores de cada grupo
    total_por_categoria = movimentacoes_categoria.groupby("categoria")["valor"].sum() 

    st.write("Gráfico de gastos por categoria:")
    st.bar_chart(total_por_categoria)

if movimentacoes_filtradas:
    movimentacoes_entrada_saida = pd.DataFrame(movimentacoes_filtradas)
    movimentacoes_entrada_saida = movimentacoes_entrada_saida [["tipo", "valor"]]
    
    total_por_tipo = movimentacoes_entrada_saida.groupby("tipo")["valor"].sum()

    st.write("Gráficos de Receitas e Despesas")
    st.bar_chart(total_por_tipo) 
else:
    st.info("Não há movimentações para gerar o gráfico.")
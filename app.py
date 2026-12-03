import streamlit as st
import pandas as pd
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

st.subheader ("Histórico de movimentações")

if movimentacoes:
    df = pd.DataFrame(movimentacoes) # transforma o dicionario em uma tabela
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

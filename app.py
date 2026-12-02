import streamlit as st
import pandas as pd
from services.financeiro import *

st.title("Meu Financeiro")
st.write("Bem-Vindo ao meu controle financeiro")

with st.form("form_movimentacao"):

    st.subheader ("Nova Movimentação") #cria o titulo da nova seção 

    descricao = st.text_input ("Descrição da movimentação")

    opc = ["RECEITA", "DESPESA"]
    tipo = st.selectbox ("Tipo", opc)

    categoria = st.text_input ("Categoria")

    data = st.date_input ("Data")

    valor = st.number_input ("Valor", min_value = 0.01, step = 0.01)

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
    df = pd.DataFrame(movimentacoes)
    df = df [["descricao", "tipo", "categoria", "data", "valor"]]# transforma o dicionario em uma tabela
    st.dataframe(df) # exibe a tabela no navegador
else: 
    st.info("Nenhuma movimentação cadastrada ainda. ")

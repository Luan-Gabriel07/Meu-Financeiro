
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from services.financeiro import *
from services.autenticacao import login 

if "usuario" not in st.session_state:
    st.session_state.usuario = None

if st.session_state.usuario is None:
    st.title ("Meu Financeiro")

    with st.form("form_login"):
        email = st.text_input("E-mail")
        senha = st.text_input("Senha", type="password")

        botao_login = st.form_submit_button("Entrar")

        if botao_login:
            usuario = login(email, senha)

            if usuario:
                st.session_state.usuario = usuario
                st.rerun()

else:

    if "movimentacoes" not in st.session_state:
        st.session_state.movimentacoes = carregar_movimentacoes()

    st.title("Meu Financeiro")
    st.write("Bem-Vindo ao meu controle financeiro")

    botao_sair = st.button ("Sair")

    if botao_sair:
        st.session_state.usuario = None
        st.session_state.pop("movimentacoes", None)
        st.session_state.pop("movimentacao_selecionada", None)
        st.rerun()

    with st.form("form_movimentacao", clear_on_submit=True): # após cadastrar a parte de add movimentações é restaurada 

        st.subheader ("Cadastrar Movimentação") #cria o titulo da nova seção 

        descricao = st.text_input ("Descrição da movimentação", key="descricao")

        opc = ["RECEITA", "DESPESA"]
        tipo = st.selectbox ("Tipo", opc, key="tipo")

        opc_categoria = ["TRABALHO", "CASA", "TRANSPORTE", "LAZER", "DÍZIMOS", "SAÚDE", "ESCOLA/FACULDADE"]
        categoria = st.selectbox ("Categoria", opc_categoria, key="categoria")

        data = st.date_input ("Data", key="data")

        valor = st.number_input ("Valor", min_value = 0.01, step = 0.01, key="valor")

        enviar = st.form_submit_button ("Cadastrar movimentação")

    if enviar ==  True:
        cadastrar_movimentacoes(st.session_state.movimentacoes,descricao,tipo,categoria,data,valor)
        st.success ("Movimentação cadastrada com sucesso!")

    saldo_disponivel, total_despesa, total_receita = calcular_saldo(st.session_state.movimentacoes)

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

    movimentacoes_filtradas = st.session_state.movimentacoes.copy()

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
        df = df [["id", "descricao", "tipo", "categoria", "data", "valor"]] # seleciona as colunas
        
        df = df.rename (columns ={ #altera os nomes das colunas 
                "id": "ID",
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


    st.subheader ("Remover movimentações")
    with st.form("form_excluir", clear_on_submit=True):
        id_excluir = st.text_input ("Insira o Id da movimentação")
        botao_excluir = st.form_submit_button ("Excluir movimentação")

        if botao_excluir:
            movimentacao_encontrada = False
            for indice, i in enumerate(st.session_state.movimentacoes):
                if id_excluir == i['id']:
                    st.session_state.movimentacoes.pop(indice)
                    excluir_movimentacao(i['id'])
                    movimentacao_encontrada = True
                    break

            if movimentacao_encontrada:
                st.info("Movimentação removida com sucesso!")
                st.rerun()
            else:
                st.info("Nenhuma movimentação foi encontrada com esse ID!")

    st.subheader ("Editar movimentações")

    with st.form("form_buscar", clear_on_submit=True):
        st.write ("Buscar movimentação")
        escolher_movimentacao = st.text_input("Insira o Id da movimentação")
        botao_editar = st.form_submit_button ("Buscar movimentação")
        
        if botao_editar:
            st.session_state.pop("movimentacao_selecionada",None)
            movimentacao_encontrada = False
            for i in st.session_state.movimentacoes:
                if escolher_movimentacao == i['id']:
                    movimentacao_encontrada = True
                    st.session_state["movimentacao_selecionada"] = i 
                    # O st.session_state é um recurso do Streamlit que permite armazenar informações e manter seus valores entre as atualizações da aplicação.
                    break
                    
                
            if movimentacao_encontrada:
                st.info("movimentação encontrada com sucesso!")
            else:
                st.info("Nenhuma movimentação foi encontrada com esse ID!")


    if "movimentacao_selecionada" in st.session_state:
            with st.form("form_editar", clear_on_submit=True):
                movimentacao = st.session_state["movimentacao_selecionada"]
                nova_descricao = st.text_input(
                    "Descrição",
                    value = movimentacao ["descricao"]
                )

                novo_tipo = st.selectbox(
                    "Tipo", 
                    opc,
                    index = opc.index(movimentacao ["tipo"])
                )

                nova_categoria = st.selectbox(
                    "Categortia", opc_categoria,
                    index = opc_categoria.index(movimentacao ["categoria"])
                )

                nova_data = st.date_input(
                    "Data",
                    value = movimentacao ["data"].date()
                )

                novo_valor = st.number_input(
                    "Valor",
                    value = movimentacao ["valor"]
                )
                    
                botao_nova_movimentacao = st.form_submit_button ("Editar movimentação")

                if botao_nova_movimentacao:
                    movimentacao["descricao"] = nova_descricao
                    movimentacao["tipo"] = novo_tipo
                    movimentacao["categoria"] = nova_categoria
                    movimentacao["data"] = datetime.combine(
                        nova_data,
                        datetime.min.time()
                    )
                    movimentacao ["valor"] = novo_valor

                    atualizar_movimentacao(movimentacao)

                    st.info ("Movimentação atualizada!")
                    st.rerun()

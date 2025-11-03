import pandas as pd
import streamlit as st
import plotly.express as px

# --- Configuração inicial ---
st.set_page_config(page_title="Análises de Acompanhamento", layout="wide")
st.title("Análises de Acompanhamento")

# --- Upload do arquivo Excel ---
arquivo = st.sidebar.file_uploader("Carregar planilha de acompanhamento", type=["xlsx"])

if arquivo is not None:
    # Lê a planilha enviada
    df = pd.read_excel(arquivo)

    # Extrai e trata a data corretamente
    if "Data da Admissão" in df.columns:
    
        df["Data"] = pd.to_datetime(df["Data da Admissão"], errors="coerce",  dayfirst=True)
        df["Mes_Ano"] = df["Data"].dt.strftime("%m/%Y")
        df["Ano"] = df["Data"].dt.strftime("%Y")
    else:
        st.error("A coluna 'Data da Admissão' não foi encontrada na planilha.")
        st.stop()

    # --- Filtros laterais ---
    st.sidebar.header("Filtros")

    ano = sorted(df["Ano"].dropna().unique().tolist())
    ano.insert(0, "Todos")
    ano_escolhido = st.sidebar.selectbox('Ano:', ano)

    # Filtro de mês e ano
    meses = sorted(df["Mes_Ano"].dropna().unique().tolist(), key=lambda x: pd.to_datetime("01/" + x, dayfirst=True))
    meses.insert(0, "Todos")
    mes_escolhido = st.sidebar.selectbox("Mês e Ano:", meses)

    # Filtro de tipo de ingresso (case-insensitive)
    df["Tipo de ingresso "] = df["Tipo de ingresso "].astype(str)
    tipos_ingresso = sorted(df["Tipo de ingresso "].str.lower().unique().tolist())
    tipos_ingresso_display = ["Todos"] + [t.title() for t in tipos_ingresso]
    ingresso_escolhido = st.sidebar.selectbox("Tipo de ingresso:", tipos_ingresso_display)
    
    df["Supervisor"] = df["Supervisor"].astype(str)
    supervisor = sorted(df["Supervisor"].str.lower().unique().tolist())
    supervisor_display = ["Todos"] + [t.title() for t in supervisor]
    supervisor_escolhido = st.sidebar.selectbox("Supervisor:", supervisor_display)

    # --- Aplicando filtros ---
    df_filt = df.copy()

    # Filtro por tipo de ingresso
    if ano_escolhido != "Todos":
        df_filt = df_filt[df_filt["Ano"].str.lower() == ano_escolhido.lower()]

    if ingresso_escolhido != "Todos":
        df_filt = df_filt[df_filt["Tipo de ingresso "].str.lower() == ingresso_escolhido.lower()]

    if supervisor_escolhido != "Todos":
        df_filt = df_filt[df_filt["Supervisor"].str.lower() == supervisor_escolhido.lower()]

    # Filtro por mês/ano
    if mes_escolhido != "Todos":
        df_filt = df_filt[df_filt["Mes_Ano"] == mes_escolhido]

    
    if "Carimbo de data/hora" in df_filt.columns:
    # Extrai tipo de demissão e padroniza (case insensitive)
        

        resumo = df_filt["Carimbo de data/hora"].value_counts().reset_index()
        resumo.columns = ["Carimbo de data/hora", "Quantidade"]

        # Total geral
        total_acompanhamento = resumo["Quantidade"].sum()
        st.markdown(
            f"<h3 style='color:#2E86C1'>Total de respostas: {total_acompanhamento}</h3>",
            unsafe_allow_html=True
        )

        
    else:
        st.warning("Coluna 'Data da Demissão - Tipo de Demissão' não encontrada na planilha.")
    # --- Exibição opcional da tabela ---

    mostrar_tabela = st.checkbox("Mostrar tabela completa filtrada")
    if mostrar_tabela:
        st.dataframe(df_filt, use_container_width=True)

    # --- Gráficos ---
    st.divider()


    graficos = [
        "1) Como você está se sentindo em relação ao seu trabalho até agora?",
        "2) O treinamento e as orientações que você recebeu foram suficientes para que você realizasse suas tarefas com confiança?",
        "3) Considerando as suas responsabilidades, como você avalia o seu desempenho até o momento?",
        "4) Como tem sido a relação com seus colegas e supervisores?",
        "5) As atividades que você está fazendo estão dentro do que você esperava para a sua função?",
        
        
    ]

    titulos = [
        "Sentimento em relação ao trabalho",
        "Suficiência nos Treinamentos e Orientações",
        "Avaliação de desempenho",
        "Relacionamento com colegas e supervisores",
        "Atividades se encaixam na função",
        
    ]

    # Criação das colunas (4 linhas x 2 colunas)
    cols = [st.columns(2) for _ in range(4)]
    colunas = [c for dupla in cols for c in dupla]

    def gera_grafico(coluna, col, titulo):
        if coluna not in df_filt.columns:
            return

        # Pega as respostas, remove espaços e divide antes da vírgula
        respostas = (
            df_filt[coluna]
            .dropna()
            .astype(str)
            .str.strip()
            .str.split(",", n=1)  # divide apenas na primeira vírgula
            .str[0]               # pega a parte antes da vírgula
            .str.strip()          # remove espaços
            .str.capitalize()     # padroniza a capitalização
        )

        # Conta quantas vezes cada resposta aparece
        cont = respostas.value_counts().reset_index()
        cont.columns = [coluna, "Quantidade"]

        if cont.empty:
            return

        # Gera o gráfico de pizza
        fig = px.pie(cont, values="Quantidade", names=coluna, title=titulo)
        fig.update_traces(textinfo="percent+value", textfont_size=13)
        col.plotly_chart(fig, use_container_width=True)


    # Gera todos os gráficos
    for i, nome in enumerate(graficos):
        gera_grafico(nome, colunas[i], titulos[i])

else:
    st.info("Envie um arquivo Excel (.xlsx) na barra lateral para iniciar a análise.")
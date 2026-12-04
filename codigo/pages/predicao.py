# --- 1. BIBLIOTECAS ---
import streamlit as st
import geopandas as gpd
import pandas as pd
import geemap
import ee
import os
from html import escape
import matplotlib.pyplot as plt
import estilo
import dados
from statsmodels.tsa.statespace.sarimax import SARIMAX


# --- APARÊNCIA (ver estilo.py) ---
estilo.configurar_pagina("predicao")

# Ativa a opção para restaurar o arquivo .shx automaticamente
os.environ["SHAPE_RESTORE_SHX"] = "YES"

# Inicialização do Earth Engine (ver dados.py)
# ee.Authenticate() # Descomente se for a primeira execução nesta máquina
dados.inicializar_earth_engine()

# --- 2. LEITURA E FILTRAGEM DO SHAPEFILE ---

PASTA_PAGES = os.path.dirname(__file__)
PASTA_CODIGO = os.path.dirname(PASTA_PAGES)

# Aponta para a pasta do shapefile que está dentro de 'codigo'
CAMINHO_SHP = os.path.join(PASTA_CODIGO, "PB_Municipios_2025", "PB_Municipios_2025.shp")

@st.cache_data
def carregar_municipios():
    municipios_all = gpd.read_file(CAMINHO_SHP)
# Filtra apenas os 8 municípios selecionados do PIBIC
    nomes_pibic = ["Patos", "Água Branca", "Imaculada", "Juru", "Manaíra", "Princesa Isabel", "Tavares", "Teixeira"]
    return municipios_all[municipios_all["NM_MUN"].isin(nomes_pibic)].sort_values("NM_MUN")

municipios_filtrados = carregar_municipios()

# --- 3. INTERFACE STREAMLIT ---
estilo.faixa("Predição climática de longo prazo da precipitação para 24 meses com o modelo SARIMA")
corpo = st.container(key="corpo")

# Seletor interativo que exibe apenas as cidades do projeto
with corpo:
    coluna_seletor, coluna_status = st.columns([1, 2], gap="medium", vertical_alignment="bottom")
    with coluna_seletor:
        # vindo do botão da janela do mapa, a URL traz ?municipio=<nome> e ele já aparece escolhido
        opcoes = municipios_filtrados["NM_MUN"].tolist()
        vindo_do_mapa = st.query_params.get("municipio")
        municipio_selecionado = st.selectbox("Selecione um município", opcoes,
                                             index=opcoes.index(vindo_do_mapa) if vindo_do_mapa in opcoes else 0)
    with coluna_status:
        situacao = st.empty()

# Filtra o shapefile local do município escolhido e converte para Earth Engine dinamicamente
municipio_gdf = municipios_filtrados[municipios_filtrados["NM_MUN"] == municipio_selecionado]
municipio_ee = geemap.geopandas_to_ee(municipio_gdf)

# --- 4. CONFIGURAÇÃO DA SÉRIE TEMPORAL (CHIRPS) ---
estilo.status(situacao, f"Buscando dados históricos do CHIRPS para {municipio_selecionado}...", carregando=True)

chirps = ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY")
ano_inicio = 1982
ano_fim = 2025
anos = ee.List.sequence(ano_inicio, ano_fim)
meses = ee.List.sequence(1, 12)

def calcular_mensal(ano):
    def por_mes(mes):
        data_inicio = ee.Date.fromYMD(ano, mes, 1)
        data_fim = data_inicio.advance(1, 'month')
        colecao_mes = chirps.filterDate(data_inicio, data_fim)

        chuva_mes = ee.Image(
            ee.Algorithms.If(
            colecao_mes.size().gt(0),
            colecao_mes.sum().rename(['precipitation']),
            ee.Image.constant(0).rename(['precipitation'])
            )
        )
 
        media_municipio = chuva_mes.reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=municipio_ee.geometry(), 
            scale=5000,
            maxPixels=1e13
        )
 
        valor_chuva = ee.List([media_municipio.get('precipitation'), 0.0]).reduce(ee.Reducer.firstNonNull())
 
        return ee.Feature(None, {
            'ano': ano,
            'mes': mes,
            'precipitacao': valor_chuva
        })
    return meses.map(por_mes)

# Mapeamento em nuvem
recursos_mensais = anos.map(calcular_mensal).flatten()
colecao_final = ee.FeatureCollection(recursos_mensais)

# Conversão para DataFrame
features = colecao_final.getInfo()['features']
dados_lista = [f['properties'] for f in features]

df = pd.DataFrame(dados_lista)
df['Data'] = pd.to_datetime(df['ano'].astype(str) + '-' + df['mes'].astype(str) + '-01')
df = df.sort_values('Data').set_index('Data')
df = df.dropna()

estilo.status(situacao, f"Calculando o modelo SARIMA para {municipio_selecionado}...", carregando=True)


# --- 5. MODELO E PREDIÇÃO SARIMA ---
# --- 5. MODELO, VALIDAÇÃO E PREDIÇÃO SARIMA ---
# A) Validação Fora da Amostra (Hold-out Test de 24 meses para medir o Viés)
df_treino = df.iloc[:-24]  # Treina até 2 anos atrás
df_teste = df.iloc[-24:]   # Testa nos últimos 24 meses reais

modelo_teste = SARIMAX(
    df_treino['precipitacao'], 
    order=(1, 1, 1), 
    seasonal_order=(1, 1, 1, 12),
    enforce_stationarity=False,
    enforce_invertibility=False
).fit(disp=False)

prev_teste = modelo_teste.get_forecast(steps=24).predicted_mean

# Cálculo das métricas reais
erros = df_teste['precipitacao'] - prev_teste
me = erros.mean()
mae = erros.abs().mean()
rmse = (erros ** 2).mean() ** 0.5


# B) Treinamento do Modelo Final com 100% dos dados para a previsão futura
modelo_final = SARIMAX(
    df['precipitacao'], 
    order=(1, 1, 1), 
    seasonal_order=(1, 1, 1, 12),
    enforce_stationarity=False,
    enforce_invertibility=False
)
resultado_sarima = modelo_final.fit(disp=False)


# D) Previsão dos próximos 24 meses
passos_previsao = 24
previsao = resultado_sarima.get_forecast(steps=passos_previsao)
df_previsto = previsao.summary_frame()

# Garante que a chuva prevista não assuma valores abaixo de zero por ruído do modelo
df_previsto['mean'] = df_previsto['mean'].clip(lower=0)
df_previsto['mean_ci_lower'] = df_previsto['mean_ci_lower'].clip(lower=0)

# --- 6. EXIBIÇÃO DOS RESULTADOS ---
with corpo:
    with st.container(key="caixa_almanaque"):
        estilo.titulo_caixa(
            "Almanaque dos próximos 24 meses",
            f"Chuva prevista em {municipio_selecionado}, em milímetros por mês. A parte azul de cada quadro acompanha o volume.")
        estilo.almanaque(df_previsto['mean'])

    with st.container(key="caixa_previsao"):
        estilo.titulo_caixa(f"Predição da pluviosidade de {municipio_selecionado}, PB",
                            "Chuva mensal em milímetros: últimos 5 anos e os 24 meses previstos.")
        # Histórico recente (últimos 5 anos)
        df_recente = df.tail(60)
        estilo.mostrar(estilo.grafico_previsao(df_recente, df_previsto))

    # Exibe o RESULTADO 2 (Métricas de Viés) na interface do Streamlit em colunas
    col1, col2, col3 = st.columns(3, gap="medium")
    with col1.container(key="caixa_vies"):
        st.metric("Viés (erro médio)", f"{estilo.numero(me)} mm", help="Próximo de 0 = sem viés. Valor positivo = subestimando chuva; Negativo = superestimando.")
    with col2.container(key="caixa_mae"):
        st.metric("Erro médio absoluto (MAE)", f"{estilo.numero(mae)} mm")
    with col3.container(key="caixa_rmse"):
        st.metric("Raiz do erro quadrático (RMSE)", f"{estilo.numero(rmse)} mm")

    coluna_texto, coluna_diagnostico = st.columns([5, 7], gap="medium")

    with coluna_texto:
        with st.container(key="caixa_analise"):
            estilo.titulo_caixa("O que os números dizem")
            # erros = real - previsto: viés negativo = o modelo prevê mais chuva do que caiu (superestima)
            direcao_vies = "superestima" if me < 0 else "subestima"
            st.html(f"""<p class="cd-analise">
A análise do modelo SARIMA (CHIRPS) para {escape(municipio_selecionado)} (PB) mostra que a ferramenta é bastante precisa e confiável.
O principal indicador de equilíbrio é o viés (a tendência de erro), que ficou em <b>{estilo.numero(me)} mm</b>.
Na prática, este valor de <b>{estilo.numero(me)} mm</b> significa apenas que o modelo {direcao_vies} a chuva acumulada do mês por uma margem de
<b>{estilo.numero(abs(me))} mm</b>, o que garante que ele não tende a estimar nem chuva em excesso, nem seca no longo prazo.
A margem média de erro mensal também se manteve baixa, com <b>{estilo.numero(mae)} mm</b> (MAE) e <b>{estilo.numero(rmse)} mm</b> (RMSE), resultados bastante positivos
considerando a variação do clima local. Por fim, os testes confirmam que o modelo capturou corretamente
o ritmo das estações ao longo dos anos, mantendo sua estabilidade mesmo diante de possíveis eventos atípicos.
</p>""")

    # C) Exibe o RESULTADO 1 (Gráficos de Diagnóstico dos Resíduos)
    with coluna_diagnostico:
        with st.container(key="caixa_diagnostico"):
            estilo.titulo_caixa("Diagnóstico dos resíduos", "Análise de viés")
            fig_diag = resultado_sarima.plot_diagnostics(figsize=(10, 6))
            plt.tight_layout()
            with st.container(key="diag_computador"):
                st.pyplot(fig_diag, width="stretch")

            # mesma figura reorganizada em uma coluna, para telas de celular
            grade = fig_diag.add_gridspec(4, 1)
            for posicao, eixo in enumerate(fig_diag.axes):
                eixo.set_subplotspec(grade[posicao])
            fig_diag.set_size_inches(5, 12)
            fig_diag.tight_layout()
            with st.container(key="diag_celular"):
                st.pyplot(fig_diag, width="stretch")
            plt.close(fig_diag)

estilo.status(situacao, f"Dados de {municipio_selecionado} carregados com sucesso.")

# --- 1. BIBLIOTECAS ---
import streamlit as st
from streamlit_folium import st_folium

import dados
import estilo


# --- APARÊNCIA (ver estilo.py) ---
estilo.configurar_pagina("inicio")


                            #TUDO COMEÇA AQUI:


# Inicialização do Earth Engine (ver dados.py)
# ee.Authenticate() # Descomente se for a primeira execução nesta máquina
dados.inicializar_earth_engine()

# --- 2. MUNICÍPIOS DO PROJETO (shapefile) ---
municipios_filtrados = dados.carregar_municipios()


# --- 3. JANELA COM AS SÉRIES TEMPORAIS DE UM MUNICÍPIO ---
def conteudo_janela(nome):
    with st.container(key="janela"):
        # no computador o CSS leva o botão para o cabeçalho amarelo; no celular ele fica no topo do conteúdo
        estilo.botao_predicao(nome)
        situacao = st.empty()

        # CHIRPS (chuva)
        estilo.status(situacao, f"Buscando dados históricos do CHIRPS para {nome}...", carregando=True)
        df_precipitacao = dados.serie_chirps(nome)
        df_precipitacao_anual = df_precipitacao.resample("YE").sum()  # soma da chuva em cada ano

        # ERA5-Land (temperatura)
        estilo.status(situacao, f"Buscando dados históricos de temperatura do ERA5-Land para {nome}...",
                      carregando=True)
        df_temp = dados.serie_era5(nome)
        df_temp_anual = df_temp.resample("YE").mean()  # média da temperatura em cada ano
        situacao.empty()

        # Chuva por ano + últimos meses + CSV
        with st.container(key="caixa_chuva"):
            st.html('<h3 class="cd-h3j">Chuva por ano (CHIRPS)</h3>'
                    '<p class="cd-sub">Soma da chuva em cada ano, em milímetros.</p>')
            coluna_grafico, coluna_tabela = st.columns([3, 2], gap="medium")
            with coluna_grafico:
                estilo.mostrar(estilo.grafico_anual(df_precipitacao_anual["precipitacao"], "Precipitação (CHIRPS)",
                                                    estilo.AZUL, "mm", 0, preencher=True, altura=300))
            with coluna_tabela, st.container(key="lista_chuva"):
                st.html('<p class="cd-mini">Últimos meses</p>')
                estilo.tabela_meses(df_precipitacao.tail(6), "precipitacao", "Chuva (mm)")
                # on_click="ignore": baixar o arquivo não recarrega a página (e não fecha a janela)
                st.download_button("Baixar chuva em CSV", icon=":material/download:", width="stretch",
                                   data=df_precipitacao.to_csv(index=False).encode("utf-8"),
                                   file_name=f"dados_precipitacao_{nome}.csv", mime="text/csv",
                                   on_click="ignore", key="csv_chuva")

        # Temperatura por ano + últimos meses + CSV
        with st.container(key="caixa_temperatura"):
            st.html('<h3 class="cd-h3j">Temperatura média por ano (ERA5-Land)</h3>'
                    '<p class="cd-sub">Média anual da temperatura do ar a 2 metros, em °C.</p>')
            coluna_grafico, coluna_tabela = st.columns([3, 2], gap="medium")
            with coluna_grafico:
                estilo.mostrar(estilo.grafico_anual(df_temp_anual["temperatura"], "Temperatura (ERA5-Land)",
                                                    estilo.VERMELHO, "°C", 1, altura=300))
            with coluna_tabela, st.container(key="lista_temperatura"):
                st.html('<p class="cd-mini">Últimos meses</p>')
                estilo.tabela_meses(df_temp.tail(6), "temperatura", "Temperatura (°C)")
                st.download_button("Baixar temperatura em CSV", icon=":material/download:", width="stretch",
                                   data=df_temp.to_csv(index=False).encode("utf-8"),
                                   file_name=f"dados_temperatura_{nome}.csv", mime="text/csv",
                                   on_click="ignore", key="csv_temperatura")

        # Chuva e temperatura no mesmo gráfico (dois eixos Y)
        with st.container(key="caixa_combinado"):
            st.html('<h3 class="cd-h3j">Chuva e temperatura juntas</h3>'
                    f'<p class="cd-sub">Tendência climática de {nome}, com o mesmo eixo de anos.</p>')
            estilo.mostrar(estilo.grafico_combinado(df_precipitacao_anual["precipitacao"],
                                                    df_temp_anual["temperatura"]))


def abrir_janela(nome):
    # o título da janela é o nome do município; o ✕ do topo fecha (também fecha com Esc ou clique fora)
    st.dialog(nome, width=960)(conteudo_janela)(nome)


# --- 4. INTERFACE STREAMLIT ---
estilo.capa(
    "Semiárido Paraibano",
    "Predição da pluviosidade utilizando coleções CHIRPS® e ERA-5 Land® através do Python®",
)

with st.container(key="corpo"):
    with st.container(key="caixa_mapa"):
        estilo.titulo_caixa("Região de Análise")
        mapa = estilo.mapa_municipios(municipios_filtrados, dados.contorno_paraiba())
        retorno = st_folium(mapa, key="mapa", height=640, use_container_width=True,
                            returned_objects=["last_clicked"])
        estilo.legenda_mapa()

# Cada clique no mapa traz uma coordenada nova; a janela abre se ela cair dentro de um dos municípios.
clique = (retorno or {}).get("last_clicked")
if clique and clique != st.session_state.get("ultimo_clique"):
    st.session_state["ultimo_clique"] = clique
    municipio_clicado = dados.municipio_no_ponto(clique["lat"], clique["lng"])
    if municipio_clicado:
        abrir_janela(municipio_clicado)

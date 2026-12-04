"""Acesso aos dados: shapefile dos municípios e séries do Earth Engine (CHIRPS e ERA5-Land).

Este módulo não desenha nada na tela (isso fica em estilo.py). As séries ficam em cache por município:
o primeiro pedido de cada município vai ao Earth Engine, os seguintes saem da memória.
"""
import os

import ee
import geemap
import geopandas as gpd
import pandas as pd
import streamlit as st
from shapely.geometry import LineString, Point

# Ativa a opção para restaurar o arquivo .shx automaticamente
os.environ["SHAPE_RESTORE_SHX"] = "YES"

PASTA_CODIGO = os.path.dirname(__file__)
CAMINHO_SHP = os.path.join(PASTA_CODIGO, "PB_Municipios_2025", "PB_Municipios_2025.shp")
PROJETO_EE = "infinite-unity-500221-h5"

# os 8 municípios estudados no PIBIC
NOMES_PIBIC = ["Patos", "Água Branca", "Imaculada", "Juru", "Manaíra", "Princesa Isabel", "Tavares", "Teixeira"]

ANO_INICIO = 1982
ANO_FIM = 2025


# =====================================================================================
# Earth Engine
# =====================================================================================
def _conta_de_servico():
    """Credenciais do Streamlit Cloud (Secrets). Sem secrets.toml, devolve None em vez de dar erro."""
    try:
        if "gcp_service_account" in st.secrets:
            return dict(st.secrets["gcp_service_account"])
    except Exception:  # rodando localmente sem secrets.toml
        pass
    return None


@st.cache_resource(show_spinner=False)
def _conectar_earth_engine():
    conta = _conta_de_servico()
    if conta:
        credenciais = ee.ServiceAccountCredentials(conta["client_email"], key_data=conta["private_key"])
        ee.Initialize(credentials=credenciais, project=PROJETO_EE)
    else:
        # localmente usa o login feito com ee.Authenticate()
        ee.Initialize(project=PROJETO_EE)
    return True


def inicializar_earth_engine():
    try:
        _conectar_earth_engine()
    except Exception as e:
        st.error(f"Erro ao inicializar o Earth Engine: {e}")


# =====================================================================================
# Shapefile
# =====================================================================================
@st.cache_data(show_spinner=False)
def carregar_municipios():
    """Os 8 municípios do projeto, em coordenadas geográficas (WGS84), em ordem alfabética."""
    municipios_all = gpd.read_file(CAMINHO_SHP)
    selecionados = municipios_all[municipios_all["NM_MUN"].isin(NOMES_PIBIC)].sort_values("NM_MUN")
    return selecionados.to_crs(4326)


@st.cache_data(show_spinner=False)
def contorno_paraiba():
    """Contorno externo do estado (união dos municípios), simplificado para o mapa."""
    municipios_all = gpd.read_file(CAMINHO_SHP).to_crs(31984)  # SIRGAS 2000 / UTM 24S, em metros
    uniao = municipios_all.geometry.buffer(50).union_all().buffer(-50).simplify(300)
    partes = getattr(uniao, "geoms", [uniao])
    maior = max(partes, key=lambda p: p.area)
    # LineString (e não o anel do polígono): o GeoJSON não aceita o tipo LinearRing
    contorno = gpd.GeoDataFrame(geometry=[LineString(maior.exterior.coords)], crs=31984).to_crs(4326)
    return contorno.to_json()


def municipio_no_ponto(lat, lng):
    """Nome do município estudado que contém o ponto clicado (ou None, se o clique foi fora deles)."""
    ponto = Point(lng, lat)
    for linha in carregar_municipios().itertuples():
        if linha.geometry.contains(ponto):
            return linha.NM_MUN
    return None


def _municipio_ee(nome):
    municipios = carregar_municipios()
    return geemap.geopandas_to_ee(municipios[municipios["NM_MUN"] == nome])


def _para_dataframe(colecao):
    features = colecao.getInfo()["features"]
    df = pd.DataFrame([f["properties"] for f in features])
    df["Data"] = pd.to_datetime(df["ano"].astype(str) + "-" + df["mes"].astype(str) + "-01")
    return df.sort_values("Data").set_index("Data").dropna()


# =====================================================================================
# Séries mensais
# =====================================================================================
@st.cache_data(show_spinner=False)
def serie_chirps(nome):
    """Chuva mensal (mm) do CHIRPS, média no município, de 1982 a 2025."""
    municipio_ee = _municipio_ee(nome)
    chirps = ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY")
    anos = ee.List.sequence(ANO_INICIO, ANO_FIM)
    meses = ee.List.sequence(1, 12)

    def calcular_mensal(ano):
        def por_mes(mes):
            data_inicio = ee.Date.fromYMD(ano, mes, 1)
            data_fim = data_inicio.advance(1, "month")
            colecao_mes = chirps.filterDate(data_inicio, data_fim)
            chuva_mes = ee.Image(ee.Algorithms.If(
                colecao_mes.size().gt(0),
                colecao_mes.sum().rename(["precipitation"]),
                ee.Image.constant(0).rename(["precipitation"]),
            ))
            media_municipio = chuva_mes.reduceRegion(
                reducer=ee.Reducer.mean(), geometry=municipio_ee.geometry(), scale=5000, maxPixels=1e13)
            valor_chuva = ee.List([media_municipio.get("precipitation"), 0.0]).reduce(ee.Reducer.firstNonNull())
            return ee.Feature(None, {"ano": ano, "mes": mes, "precipitacao": valor_chuva})
        return meses.map(por_mes)

    return _para_dataframe(ee.FeatureCollection(anos.map(calcular_mensal).flatten()))


@st.cache_data(show_spinner=False)
def serie_era5(nome):
    """Temperatura média mensal do ar a 2 m (°C) do ERA5-Land, média no município, de 1982 a 2025."""
    municipio_ee = _municipio_ee(nome)
    era5 = ee.ImageCollection("ECMWF/ERA5_LAND/DAILY_AGGR")
    anos = ee.List.sequence(ANO_INICIO, ANO_FIM)
    meses = ee.List.sequence(1, 12)

    def calcular_temperatura_mensal(ano):
        def por_mes(mes):
            data_inicio = ee.Date.fromYMD(ano, mes, 1)
            data_fim = data_inicio.advance(1, "month")
            colecao_mes = era5.filterDate(data_inicio, data_fim)
            # média mensal da banda 'temperature_2m', de Kelvin para Celsius
            temp_mes = ee.Image(ee.Algorithms.If(
                colecao_mes.size().gt(0),
                colecao_mes.select("temperature_2m").mean().subtract(273.15).rename(["temperatura"]),
                ee.Image.constant(0).rename(["temperatura"]),
            ))
            media_municipio = temp_mes.reduceRegion(
                reducer=ee.Reducer.mean(), geometry=municipio_ee.geometry(),
                scale=11132,  # resolução espacial do ERA5-Land (aprox. 11 km)
                maxPixels=1e13)
            valor_temp = ee.List([media_municipio.get("temperatura"), 0.0]).reduce(ee.Reducer.firstNonNull())
            return ee.Feature(None, {"ano": ano, "mes": mes, "temperatura": valor_temp})
        return meses.map(por_mes)

    return _para_dataframe(ee.FeatureCollection(anos.map(calcular_temperatura_mensal).flatten()))

"""Visual do site no estilo cordel/xilogravura.

Este módulo cuida apenas da aparência: não acessa o Earth Engine nem altera dados.
"""
from html import escape

import folium
import plotly.graph_objects as go
import streamlit as st

TINTA = "#17130f"
AMARELO = "#f6c445"
AZUL = "#1f5fbf"
VERMELHO = "#c8361d"

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

PAGINAS = {
    "inicio": ("pagina_inicial.py", "Página inicial", ":material/map:"),
    "predicao": ("pages/predicao.py", "Predição climática", ":material/rainy:"),
}

# =====================================================================================
# CSS
# =====================================================================================
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Alfa+Slab+One&family=Atkinson+Hyperlegible:wght@400;700&display=swap');

/* ---------- Estrutura geral ---------- */
.stApp, .stApp p, .stApp label, .stApp input, .stApp li, .stApp td, .stApp th,
.stApp [data-baseweb="select"], [data-baseweb="popover"] li,
[data-testid="stDialog"], [data-testid="stDialog"] p, [data-testid="stDialog"] td, [data-testid="stDialog"] th,
[data-testid="stDialog"] button {
    font-family: 'Atkinson Hyperlegible', sans-serif;
}
[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none; }
[data-testid="stMainBlockContainer"] { max-width: 100%; padding: 0 0 48px; }
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] { gap: 0; }

.cd-h1, .cd-h2, .cd-h3, .cd-marca {
    font-family: 'Alfa Slab One', serif; font-weight: 400; line-height: 1.14;
    color: #17130f; margin: 0; padding: 0;
}
.cd-h2 { font-size: 25px; }
.cd-h3 { font-size: 22px; margin: 16px 0 8px; }
.cd-sub { font-size: 14.5px; margin: 6px 0 0; color: #17130f; }

/* ---------- Barra do topo ---------- */
.st-key-topo {
    background: #17130f; flex-direction: row; flex-wrap: wrap; align-items: center;
    justify-content: space-between; gap: 12px;
    padding: 12px max(48px, calc((100% - 1248px) / 2)); min-height: 72px;
}
.st-key-topo > div { width: auto !important; flex: 0 0 auto; }
.stApp .cd-marca { font-family: 'Alfa Slab One', serif; color: #f6c445; font-size: 23px; margin: 0; }
.st-key-nav { flex-direction: row; flex-wrap: wrap; gap: 10px; }
.st-key-nav > div, .st-key-nav [data-testid="stPageLink"] { width: auto !important; }
.st-key-nav a {
    min-height: 46px; padding: 0 18px; margin: 0; border: 2px solid #fff; border-radius: 0;
    background: transparent; justify-content: center; align-items: center;
}
.st-key-nav a p { color: #fff; font-weight: 700; font-size: 15px; }
.st-key-nav a:hover { background: #3a332b; }
.st-key-nav a > span:has([data-testid="stIconMaterial"]) { display: none; }

/* ---------- Capa e faixa de título ---------- */
.st-key-capa, .st-key-faixa {
    background: #f6c445; border-bottom: 4px solid #17130f;
    padding-left: max(48px, calc((100% - 1248px) / 2));
    padding-right: max(48px, calc((100% - 1248px) / 2));
}
.st-key-capa { padding-top: 36px; }
.st-key-faixa { padding-top: 30px; padding-bottom: 26px; }
.st-key-faixa .cd-h1 { font-size: 36px; max-width: 34ch; }
.st-key-capa [data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"]:has(> .cd-tabela) { margin-bottom: 0; }
.cd-capa { display: grid; grid-template-columns: 1fr 1fr; gap: 40px; align-items: end; }
.cd-capa .cd-h1 { font-size: 66px; }
.cd-capa-texto { padding-bottom: 34px; }
.cd-capa p { font-size: 17px; font-weight: 700; max-width: 50ch; margin: 18px 0 0; color: #17130f; }
.cd-capa svg { display: block; width: 100%; height: auto; }

.st-key-corpo {
    max-width: 1344px; width: 100%; margin: 0 auto; padding: 34px 48px 0; gap: 34px;
}

/* ---------- Caixas ---------- */
[class*="st-key-caixa"] {
    background: #fff; border: 3px solid #17130f; box-shadow: 7px 7px 0 #17130f;
    padding: 22px 24px;
}

/* ---------- Mapa interativo ---------- */
.st-key-caixa_mapa iframe { border: 3px solid #17130f !important; display: block; }
.cd-legenda { display: flex; flex-wrap: wrap; gap: 8px 20px; margin: 12px 0 0; font-size: 14px; color: #17130f; }
.cd-legenda i { display: inline-block; width: 18px; height: 13px; margin-right: 7px; vertical-align: -1px; border: 2px solid; }
.cd-legenda .mun { background: rgba(246,196,69,.45); border-color: #c99512; }
.cd-legenda .hover { background: rgba(31,95,191,.5); border-color: #1f5fbf; }
.cd-legenda .pb { border: 2px dashed #6d655c; }

/* ---------- Janela das séries (st.dialog) ---------- */
/* a janela é desenhada fora do .stApp: [role=dialog] > botão ✕, título (h2) e conteúdo */
[data-testid="stDialog"] { background: rgba(23,19,15,.62); }
/* caixa do próprio Streamlit em volta da janela: some, para valer a borda e a sombra do site */
[data-testid="stDialog"] > div { background: transparent; border-radius: 0; box-shadow: none; overflow: visible; }
[data-testid="stDialog"] [role="dialog"] {
    position: relative; display: flex; flex-direction: column; overflow: hidden; flex: 1 1 auto; width: 100%;
    max-height: calc(100vh - 76px); padding: 0; margin: 0;
    background: #fffdf6; border: 3px solid #17130f; border-radius: 0; box-shadow: 10px 10px 0 #17130f;
}
/* cabeçalho amarelo, sempre visível */
[data-testid="stDialog"] [role="dialog"] > h2 {
    flex: none; margin: 0; padding: 16px 84px 16px 22px; background: #f6c445; border-bottom: 3px solid #17130f;
    font-family: 'Alfa Slab One', serif; font-weight: 400; font-size: 30px; line-height: 1.15; color: #17130f;
    display: block;
}
[data-testid="stDialog"] [role="dialog"] > h2 * { font: inherit; color: inherit; }
[data-testid="stDialog"] [role="dialog"] > h2::after {
    content: "Séries de 1982 a 2025 · CHIRPS (chuva) e ERA5-Land (temperatura)"; display: block; margin-top: 4px;
    font: 400 14.5px/1.4 'Atkinson Hyperlegible', sans-serif; color: #17130f;
}
/* só o conteúdo rola */
[data-testid="stDialog"] [role="dialog"] > div { flex: 1 1 auto; overflow-y: auto; padding: 0; }
/* botão ✕ */
[data-testid="stDialog"] [role="dialog"] > button[aria-label="Close"] {
    position: absolute; z-index: 6; top: 18px; right: 22px;
    width: 46px; height: 46px; border: 3px solid #17130f; border-radius: 0; background: #fff; color: #17130f;
}
[data-testid="stDialog"] [role="dialog"] button[aria-label="Close"]:hover { background: #17130f; color: #f6c445; }
[data-testid="stDialog"] [role="dialog"] button[aria-label="Close"] svg { width: 22px; height: 22px; }
.st-key-janela { padding: 22px 46px 40px; gap: 24px; }
.st-key-janela [class*="st-key-caixa"] { padding: 18px 20px; box-shadow: 5px 5px 0 #17130f; }
.cd-h3j { font-family: 'Alfa Slab One', serif; font-weight: 400; font-size: 20px; line-height: 1.2; margin: 0; color: #17130f; }
.cd-mini, [data-testid="stDialog"] p.cd-mini { font-family: 'Alfa Slab One', serif; font-weight: 400; font-size: 16px; margin: 4px 0 6px; color: #17130f; }

/* ---------- Botão da predição: preto, texto amarelo e "onda de radar" lenta e discreta ---------- */
/* dois anéis finos saem do botão, um atrás do outro, e somem devagar */
@keyframes cd-radar {
    0%   { inset: -3px;  opacity: .55; border-width: 2px; }
    70%  { inset: -13px; opacity: 0;   border-width: 1px; }
    100% { inset: -13px; opacity: 0;   border-width: 1px; }
}
.st-key-botao_predicao [data-testid="stPageLink"], .st-key-botao_predicao [data-testid="stPageLink"] > div { width: 100% !important; }
.st-key-botao_predicao a {
    position: relative; display: flex; justify-content: space-between; align-items: center; gap: 12px; width: 100%;
    min-height: 60px; padding: 8px 8px 8px 16px; margin: 0; overflow: visible;
    background: #17130f; border: 3px solid #17130f; border-radius: 0; box-shadow: 4px 4px 0 #17130f;
}
.st-key-botao_predicao a::before, .st-key-botao_predicao a::after {
    content: ""; position: absolute; inset: -3px; border: 2px solid #17130f; opacity: 0; pointer-events: none;
    animation: cd-radar 4s ease-out infinite;
}
.st-key-botao_predicao a::after { animation-delay: 2s; }
.st-key-botao_predicao a:hover, .st-key-botao_predicao a:focus-visible { background: #17130f; }
.st-key-botao_predicao a:hover::before, .st-key-botao_predicao a:hover::after { animation-play-state: paused; }
.st-key-botao_predicao a p {
    font: 700 16px/1.25 'Atkinson Hyperlegible', sans-serif; color: #f6c445; white-space: normal; margin: 0;
}
.st-key-botao_predicao a p::after {
    content: "Próximos 24 meses com o modelo SARIMA"; display: block; margin-top: 2px;
    font-weight: 400; font-size: 12.5px; color: #fff;
}
.st-key-botao_predicao a > span:has([data-testid="stIconMaterial"]) {
    flex: none; order: 2; width: 40px; height: 40px; margin: 0; display: grid; place-items: center; background: #f6c445;
}
.st-key-botao_predicao a [data-testid="stIconMaterial"] { color: #17130f; font-size: 24px; }
/* no computador o botão sobe para o cabeçalho amarelo, entre o título e o ✕ */
@media (min-width: 641px) {
    [data-testid="stDialog"] [role="dialog"] > h2 { padding-right: 468px; }
    /* os blocos em volta do botão não podem servir de referência de posição: quem manda é a janela */
    [data-testid="stDialog"] [role="dialog"] > div :has(.st-key-botao_predicao),
    [data-testid="stDialog"] [role="dialog"] > div:has(.st-key-botao_predicao) { position: static; }
    .st-key-botao_predicao { position: absolute; z-index: 6; top: 14px; right: 88px; width: 360px; }
    /* o invólucro vazio que ficou no lugar do botão não pode ocupar espaço no topo do conteúdo */
    .st-key-janela > [data-testid="stLayoutWrapper"]:has(.st-key-botao_predicao) { display: contents; }
}
@media (prefers-reduced-motion: reduce) {
    .st-key-botao_predicao a::before, .st-key-botao_predicao a::after { animation: none; display: none; }
}

/* ---------- Seletor de município e situação do carregamento ---------- */
[data-testid="stSelectbox"] label p { font-weight: 700; font-size: 16px; color: #17130f; }
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stSelectbox"] [role="group"] {
    min-height: 52px; background: #fff; border: 3px solid #17130f; border-radius: 0;
    box-shadow: 5px 5px 0 #17130f; font-weight: 700; font-size: 18px;
}
.stApp [data-testid="stSelectbox"] input { font-family: 'Atkinson Hyperlegible', sans-serif; font-weight: 700; font-size: 18px; color: #17130f; }
.cd-status { margin: 0; padding-bottom: 14px; font-size: 15px; color: #17130f; }
.cd-status.carregando::before {
    content: ''; display: inline-block; width: 14px; height: 14px; margin-right: 10px; vertical-align: -2px;
    border: 3px solid #17130f; border-right-color: transparent; border-radius: 50%;
    animation: cd-gira .8s linear infinite;
}
@keyframes cd-gira { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { .cd-status.carregando::before { animation: none; } }

/* ---------- Tabelas e download ---------- */
:is(.stApp, [data-testid="stDialog"]) .cd-tabela thead, :is(.stApp, [data-testid="stDialog"]) .cd-tabela tr { border: 0; }
.cd-tabela { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; margin: 0; }
:is(.stApp, [data-testid="stDialog"]) .cd-tabela th, :is(.stApp, [data-testid="stDialog"]) .cd-tabela td { border: 0; padding: 7px 4px; text-align: right; color: #17130f; }
:is(.stApp, [data-testid="stDialog"]) .cd-tabela th:first-child, :is(.stApp, [data-testid="stDialog"]) .cd-tabela td:first-child { text-align: left; }
:is(.stApp, [data-testid="stDialog"]) .cd-tabela th { font-size: 14px; border-bottom: 3px solid #17130f; }
:is(.stApp, [data-testid="stDialog"]) .cd-tabela td { border-bottom: 1.5px dashed #6d655c; }
[data-testid="stDownloadButton"], [data-testid="stDownloadButton"] button { width: 100%; }
[data-testid="stDownloadButton"] button {
    min-height: 52px; background: #17130f; color: #fff; border: 0; border-radius: 0;
}
[data-testid="stDownloadButton"] button:hover { background: #3a332b; color: #fff; }
[data-testid="stDownloadButton"] button p { font-weight: 700; color: #fff; }

/* ---------- Almanaque ---------- */
.cd-meses {
    display: grid; grid-template-columns: repeat(12, 1fr); gap: 3px;
    background: #17130f; border: 3px solid #17130f;
}
.cd-mes {
    position: relative; overflow: hidden; height: 136px; background: #fff; padding-top: 6px;
    display: flex; flex-direction: column; align-items: center; line-height: 1.35;
}
.cd-mes i {
    position: absolute; left: 0; right: 0; bottom: 0; min-height: 3px;
    height: calc((100% - 60px) * var(--f)); background: #a9c8f2; border-top: 3px solid #1f5fbf;
}
.cd-mes span, .cd-mes b { position: relative; font-size: 14px; color: #17130f; }
.cd-mes b { font-size: 19px; }

/* ---------- Métricas ---------- */
.st-key-caixa_vies { background: #f6c445; }
.stApp [data-testid="stMetricLabel"] p { font-weight: 700; font-size: 14px; white-space: normal; color: #17130f; }
.stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricValue"] * {
    font-family: 'Alfa Slab One', serif; font-size: 34px; color: #17130f;
}
.cd-analise { margin: 0; line-height: 1.65; color: #17130f; }

/* Diagnóstico: 2 x 2 no computador, uma coluna no celular */
.st-key-diag_celular { display: none; }

/* ---------- Telas médias ---------- */
@media (max-width: 1000px) {
    .cd-meses { grid-template-columns: repeat(6, 1fr); }
    .cd-capa .cd-h1 { font-size: 48px; }
}

/* tablet: colunas lado a lado ficariam espremidas, então são empilhadas */
@media (max-width: 900px) {
    [data-testid="stHorizontalBlock"]:has(.st-key-caixa_mapa, [class*="st-key-caixa_tabela"], .st-key-caixa_diagnostico) {
        flex-wrap: wrap;
    }
    [data-testid="stHorizontalBlock"]:has(.st-key-caixa_mapa, [class*="st-key-caixa_tabela"], .st-key-caixa_diagnostico)
    > [data-testid="stColumn"] { flex: 1 1 100%; width: 100%; }
}

/* ---------- Celular ---------- */
@media (max-width: 640px) {
    [data-testid="stMainBlockContainer"] { padding-bottom: 112px; }
    .st-key-topo { padding: 12px 18px; min-height: 56px; }
    .cd-marca { font-size: 19px; }

    /* o menu vira uma barra fixa no rodapé, ao alcance do polegar */
    .st-key-nav {
        position: fixed; left: 0; right: 0; bottom: 0; z-index: 999990; background: #17130f;
        display: grid !important; grid-template-columns: repeat(2, 1fr); gap: 0;
        width: 100% !important;
    }
    .st-key-nav [data-testid="stLayoutWrapper"], .st-key-nav [data-testid="stElementContainer"],
    .st-key-nav [data-testid="stPageLink"], .st-key-nav [data-testid="stPageLink"] > div { width: 100% !important; }
    .st-key-nav [data-testid="stElementContainer"] { margin: 0 !important; }
    .st-key-nav a { width: 100%; height: 72px; border: 0; padding: 0; flex-direction: column; gap: 4px; }
    .st-key-nav a > span:has([data-testid="stIconMaterial"]) { display: block; margin: 0; }
    .st-key-nav a [data-testid="stIconMaterial"] { color: #fff; font-size: 24px; margin: 0; }
    .st-key-nav a > span:not(:has([data-testid="stIconMaterial"])) { display: none; }
    .st-key-nav a::after { font-size: 12px; font-weight: 700; color: #fff; }
    .st-key-nav_inicio a::after { content: "Início"; }
    .st-key-nav_predicao a::after { content: "Predição"; }

    /* no toque, os ícones de zoom ficavam por cima das legendas */
    .stApp .modebar { display: none !important; }

    .st-key-capa { padding: 20px 18px 0; }
    .st-key-faixa { padding: 20px 18px; }
    .st-key-faixa .cd-h1 { font-size: 23px; }
    .cd-capa { grid-template-columns: 1fr; gap: 14px; }
    .cd-capa-texto { padding-bottom: 0; }
    .cd-capa .cd-h1 { font-size: 40px; }
    .cd-capa p { font-size: 15px; margin-top: 12px; }

    .st-key-corpo { padding: 22px 18px 0; gap: 26px; }
    [class*="st-key-caixa"] { padding: 16px 14px; box-shadow: 5px 5px 0 #17130f; }
    .st-key-caixa_mapa { padding-left: 8px; padding-right: 8px; }
    .cd-h2 { font-size: 21px; }
    /* janela no celular: ocupa a tela e perde as margens largas */
    [data-testid="stDialog"] [role="dialog"] { box-shadow: none; max-height: 100vh; }
    [data-testid="stDialog"] [role="dialog"] h2, [data-testid="stDialog"] [role="dialog"] h2 * { font-size: 24px; }
    [data-testid="stDialog"] [role="dialog"] h2::after { padding-right: 52px; }
    .st-key-janela { padding: 16px 16px 28px; }
    .cd-status { padding-bottom: 0; }
    .cd-meses { grid-template-columns: repeat(4, 1fr); }
    .cd-mes { height: 112px; }
    .stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricValue"] div { font-size: 28px; }
    .st-key-diag_computador { display: none; }
    .st-key-diag_celular { display: flex; }
}
</style>
"""


def configurar_pagina(atual):
    """Primeira chamada de cada página: título da aba, CSS e menu."""
    st.set_page_config(page_title="Clima no Semiárido", page_icon="🌵", layout="wide",
                       initial_sidebar_state="collapsed")
    st.html(CSS)
    st.html(f"<style>.st-key-nav_{atual} a, .st-key-nav_{atual} a:hover {{background:{AMARELO};border-color:{AMARELO}}}"
            f".st-key-nav .st-key-nav_{atual} a p, .st-key-nav .st-key-nav_{atual} a::after,"
            f".st-key-nav .st-key-nav_{atual} a [data-testid='stIconMaterial'] {{color:{TINTA}}}</style>")
    # o Streamlit Cloud sobrepõe selos nos 46px de baixo: no celular o menu fica acima deles
    if "streamlit.app" in (st.context.url or ""):
        st.html("<style>@media (max-width:640px){.st-key-nav{padding-bottom:46px}"
                "[data-testid='stMainBlockContainer']{padding-bottom:158px}}</style>")

    with st.container(key="topo"):
        st.html('<p class="cd-marca">Clima no Semiárido</p>')
        with st.container(key="nav"):
            for chave, (arquivo, rotulo, icone) in PAGINAS.items():
                with st.container(key=f"nav_{chave}"):
                    st.page_link(arquivo, label=rotulo, icon=icone)


def titulo_caixa(titulo, subtitulo=None):
    sub = f'<p class="cd-sub">{escape(subtitulo)}</p>' if subtitulo else ""
    st.html(f'<h2 class="cd-h2">{escape(titulo)}</h2>{sub}')


def faixa(titulo):
    with st.container(key="faixa"):
        st.html(f'<h1 class="cd-h1">{escape(titulo)}</h1>')


def status(espaco, texto, carregando=False):
    classe = "cd-status carregando" if carregando else "cd-status"
    espaco.html(f'<p class="{classe}" role="status">{escape(texto)}</p>')


def numero(valor, casas=2):
    """Formata no padrão brasileiro (só para exibição)."""
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# =====================================================================================
# Capa: xilogravura (sol, nuvem, chuva, serra e mandacaru)
# =====================================================================================
def _xilogravura():
    raios = "".join(f'<path d="M-9 -66L0 -104L9 -66Z" transform="rotate({a})"/>' for a in range(0, 360, 24))
    gotas = "".join(f'<path d="M{x} {y}l-11 30"/>' for x, y in [
        (262, 150), (292, 162), (322, 150), (352, 164), (382, 150), (412, 160), (277, 198), (307, 210),
        (337, 196), (367, 212), (397, 200), (427, 206), (292, 246), (352, 252), (412, 244)])
    sulcos = "".join(f'<path d="M{20 + i * 58} {342 + (i % 3) * 9}q22 -9 46 0"/>' for i in range(10))
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 380" role="img" '
        'aria-label="Xilogravura de sol, nuvem de chuva, serra e mandacaru">'
        f'<g transform="translate(112 122)" fill="{TINTA}">{raios}<circle r="54"/>'
        f'<circle r="40" fill="none" stroke="{AMARELO}" stroke-width="4"/>'
        f'<circle r="24" fill="none" stroke="{AMARELO}" stroke-width="4" stroke-dasharray="9 6"/></g>'
        f'<path fill="{TINTA}" d="M252 128c-34 0-38-48-2-52 2-36 52-46 68-18 22-34 82-22 80 22 38-8 62 48 18 48z"/>'
        f'<g fill="none" stroke="{AMARELO}" stroke-width="4" stroke-linecap="round"><path d="M250 112q30 12 62 0"/>'
        '<path d="M270 90q24 -14 44 2"/><path d="M322 62q30 -16 54 14"/><path d="M340 112q34 12 72 -4"/></g>'
        f'<g fill="none" stroke="{TINTA}" stroke-width="7" stroke-linecap="round">{gotas}</g>'
        f'<path fill="{TINTA}" d="M0 330L96 272l52 30 92-62 70 58 62-34 84 62 66-40 78 44v50H0z"/>'
        f'<path fill="{TINTA}" d="M0 322h600v58H0z"/>'
        f'<g fill="none" stroke="{AMARELO}" stroke-width="4" stroke-linecap="round">{sulcos}'
        '<path d="M104 288l30 18M228 262l-34 24M250 262l38 32M376 276l30 24M520 304l-32 20"/></g>'
        f'<g fill="none" stroke="{TINTA}" stroke-linecap="round" stroke-linejoin="round">'
        '<path stroke-width="34" d="M506 330V150"/><path stroke-width="25" d="M504 262h-42v-62M508 236h46v-70"/></g>'
        f'<g fill="none" stroke="{AMARELO}" stroke-width="3" stroke-dasharray="10 9">'
        '<path d="M499 156v168M514 162v162M462 204v50M554 170v60"/></g></svg>'
    )


def capa(titulo, subtitulo):
    with st.container(key="capa"):
        st.markdown(
            f'<div class="cd-capa"><div class="cd-capa-texto"><div class="cd-h1" role="heading" aria-level="1">'
            f'{escape(titulo)}</div><p>{escape(subtitulo)}</p></div><div>{_xilogravura()}</div></div>',
            unsafe_allow_html=True)


# =====================================================================================
# Mapa interativo (Leaflet via folium), sobre imagem de satélite
# =====================================================================================
_SATELITE = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
_TOPOGRAFICO = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}"

# o mapa roda dentro de um iframe: o CSS dos rótulos precisa ir junto com ele
_CSS_MAPA = """
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@700&display=swap">
<style>
.leaflet-container { font-family: 'Atkinson Hyperlegible', sans-serif; background: #17130f; }
.cd-rotulo { pointer-events: none; }
.cd-rotulo div {
    transform: translate(-50%, -50%); white-space: nowrap; font: 700 14px 'Atkinson Hyperlegible', sans-serif;
    color: #fff; text-shadow: 0 0 3px #000, 0 0 3px #000, 0 0 6px #000;
}
.leaflet-interactive { cursor: pointer; }
.leaflet-control-attribution { font: 400 11px/1.4 Arial, sans-serif; }
</style>
"""



def mapa_municipios(municipios, contorno_pb):
    """Mapa com os municípios estudados em amarelo (azul ao passar o mouse) e o limite da Paraíba."""
    oeste, sul, leste, norte = municipios.total_bounds
    mapa = folium.Map(tiles=None, zoom_control=True, scrollWheelZoom=False, control_scale=False,
                      location=[(sul + norte) / 2, (oeste + leste) / 2], zoom_start=9)
    folium.TileLayer(_SATELITE, attr="Tiles © Esri — World Imagery", name="Satélite", max_zoom=18).add_to(mapa)
    folium.TileLayer(_TOPOGRAFICO, attr="Tiles © Esri — Topo Map", name="Topográfico", max_zoom=18,
                     show=False).add_to(mapa)

    folium.GeoJson(contorno_pb, name="Limite da Paraíba", interactive=False, control=False,
                   style_function=lambda _: {"color": "#ffffff", "weight": 2.2, "dashArray": "6 5",
                                             "opacity": .9, "fill": False}).add_to(mapa)
    folium.GeoJson(
        municipios[["NM_MUN", "geometry"]].to_json(), name="Municípios estudados", control=False,
        style_function=lambda _: {"color": AMARELO, "weight": 3, "fillColor": AMARELO, "fillOpacity": .32},
        highlight_function=lambda _: {"color": AZUL, "weight": 4, "fillColor": AZUL, "fillOpacity": .45},
    ).add_to(mapa)
    for linha in municipios.itertuples():
        ponto = linha.geometry.representative_point()
        folium.Marker([ponto.y, ponto.x], interactive=False, icon=folium.DivIcon(
            class_name="cd-rotulo", icon_size=(0, 0), html=f"<div>{escape(linha.NM_MUN)}</div>")).add_to(mapa)

    folium.LayerControl(position="topright", collapsed=True).add_to(mapa)
    mapa.get_root().header.add_child(folium.Element(_CSS_MAPA))
    mapa.fit_bounds([[sul, oeste], [norte, leste]], padding=(24, 24))
    return mapa


def legenda_mapa():
    st.html('<div class="cd-legenda"><span><i class="mun"></i>Municípios estudados</span>'
            '<span><i class="hover"></i>Município sob o mouse</span>'
            '<span><i class="pb"></i>Limite da Paraíba</span></div>')


def botao_predicao(nome):
    """Botão preto com "batimento" que leva à página de predição já no município escolhido."""
    with st.container(key="botao_predicao"):
        st.page_link("pages/predicao.py", label=f"Ver a predição de chuva para {nome}",
                     icon=":material/arrow_forward:", icon_position="right",
                     query_params={"municipio": nome}, width="stretch")

# =====================================================================================
# Tabela e almanaque
# =====================================================================================
def tabela_meses(df, coluna, titulo_coluna):
    linhas = "".join(
        f"<tr><td>{MESES[data.month - 1]}/{data.year}</td><td>{numero(valor, 1)}</td></tr>"
        for data, valor in df[coluna].items())
    st.markdown(f'<table class="cd-tabela"><thead><tr><th>Mês</th><th>{titulo_coluna}</th></tr></thead>'
                f"<tbody>{linhas}</tbody></table>", unsafe_allow_html=True)


def almanaque(previsao):
    """Um quadro por mês previsto; a altura do azul é proporcional ao volume de chuva."""
    maximo = max(previsao.max(), 1e-9)
    blocos = []
    for ano in sorted(set(previsao.index.year)):
        quadros = "".join(
            f'<div class="cd-mes" style="--f:{valor / maximo:.4f}"><i></i><span>{MESES[data.month - 1]}</span>'
            f"<b>{numero(valor, 0)}</b></div>"
            for data, valor in previsao[previsao.index.year == ano].items())
        blocos.append(f'<h3 class="cd-h3">{ano}</h3><div class="cd-meses">{quadros}</div>')
    st.html("".join(blocos))


# =====================================================================================
# Gráficos (Plotly)
# =====================================================================================
FONTE = "Atkinson Hyperlegible, sans-serif"


def _estilizar(fig, altura):
    fig.update_layout(
        template="plotly_white", height=altura, margin=dict(l=0, r=8, t=34, b=0),
        font=dict(family=FONTE, color=TINTA, size=13), separators=",.",
        paper_bgcolor="#fff", plot_bgcolor="#fff", hovermode="x unified", dragmode=False,
        hoverlabel=dict(bgcolor="#fff", bordercolor=TINTA, font=dict(family=FONTE, color=TINTA)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    fig.update_xaxes(showgrid=False, linecolor=TINTA, automargin=True)
    fig.update_yaxes(gridcolor="#d9d3c7", griddash="dot", zeroline=False, automargin=True)
    return fig


def mostrar(fig):
    st.plotly_chart(fig, width="stretch", theme=None, config={"displaylogo": False})


def _area(cor, opacidade):
    r, g, b = (int(cor[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r},{g},{b},{opacidade})"


def grafico_anual(serie, nome, cor, unidade, casas, preencher=False, altura=340):
    """Linha anual com o maior e o menor valor identificados."""
    # os totais anuais são datados em 31/12; no eixo, cada ponto fica sobre o próprio ano
    serie = serie.set_axis(serie.index.year)
    fig = go.Figure(go.Scatter(
        x=serie.index, y=serie, mode="lines", name=nome, line=dict(color=cor, width=2.8),
        fill="tozeroy" if preencher else None, fillcolor=_area(cor, .16),
        hovertemplate=f"%{{y:,.{casas}f}} {unidade}<extra></extra>",
    ))
    meio = serie.index[len(serie) // 2]
    for data, desvio in ((serie.idxmax(), -22), (serie.idxmin(), 22)):
        a_direita = data <= meio
        fig.add_trace(go.Scatter(
            x=[data], y=[serie[data]], mode="markers", showlegend=False, hoverinfo="skip",
            marker=dict(size=10, color=cor, line=dict(color=TINTA, width=2))))
        fig.add_annotation(
            x=data, y=serie[data], text=f"<b>{data}: {numero(serie[data], casas)} {unidade}</b>",
            showarrow=False, yshift=desvio * .7, xshift=8 if a_direita else -8,
            xanchor="left" if a_direita else "right", bgcolor="rgba(255,255,255,.85)")
    _estilizar(fig, altura).update_layout(showlegend=False)
    fig.update_xaxes(tickformat="d", hoverformat="d")
    if preencher:
        fig.update_yaxes(rangemode="tozero")
    return fig


def grafico_combinado(chuva, temperatura):
    """Um gráfico só, com dois eixos Y: chuva (mm) à esquerda e temperatura (°C) à direita."""
    chuva = chuva.set_axis(chuva.index.year)
    temperatura = temperatura.set_axis(temperatura.index.year)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=chuva.index, y=chuva, name="Precipitação (CHIRPS)", yaxis="y",
                             line=dict(color=AZUL, width=2.5), hovertemplate="%{y:,.0f} mm"))
    fig.add_trace(go.Scatter(x=temperatura.index, y=temperatura, name="Temperatura (ERA5-Land)", yaxis="y2",
                             line=dict(color=VERMELHO, width=2.5), hovertemplate="%{y:,.1f} °C"))
    _estilizar(fig, 400).update_layout(
        margin=dict(l=0, r=0, t=40, b=0),
        yaxis=dict(title=dict(text="Precipitação (mm)", font=dict(color=AZUL)), tickfont=dict(color=AZUL),
                   rangemode="tozero"),
        yaxis2=dict(title=dict(text="Temperatura (°C)", font=dict(color=VERMELHO)), tickfont=dict(color=VERMELHO),
                    overlaying="y", side="right", showgrid=False, zeroline=False, automargin=True,
                    tickformat=".1f", nticks=6),
    )
    fig.update_xaxes(tickformat="d", hoverformat="d")
    return fig


def grafico_previsao(historico, previsto):
    """Histórico recente, previsão SARIMA e intervalo de 95%."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=historico.index, y=historico["precipitacao"], name="Histórico (CHIRPS)", mode="lines",
        line=dict(color=AZUL, width=2.6), hovertemplate="%{y:,.1f} mm"))
    fig.add_trace(go.Scatter(
        x=previsto.index, y=previsto["mean"], name="Predição SARIMA", mode="lines",
        line=dict(dash="dash", color=VERMELHO, width=3), hovertemplate="%{y:,.1f} mm"))
    fig.add_trace(go.Scatter(
        x=previsto.index.tolist() + previsto.index.tolist()[::-1],
        y=previsto["mean_ci_upper"].tolist() + previsto["mean_ci_lower"].tolist()[::-1],
        fill="toself", fillcolor=_area(VERMELHO, .16), line=dict(color="rgba(0,0,0,0)"),
        hoverinfo="skip", showlegend=True, name="Margem de erro (95%)"))
    fig.add_vline(x=previsto.index[0], line=dict(color=TINTA, width=2, dash="dot"))
    fig.add_annotation(x=previsto.index[0], y=1, yref="paper", text="<b>previsão</b>", showarrow=False,
                       xanchor="left", yanchor="top", xshift=6)
    _estilizar(fig, 420).update_layout(margin=dict(t=48))
    fig.update_xaxes(hoverformat="%m/%Y", dtick="M12", tickformat="%Y")
    fig.update_yaxes(rangemode="tozero", title_text=None)
    return fig

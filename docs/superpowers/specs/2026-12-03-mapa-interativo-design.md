# Mapa interativo na página inicial (Modelo C)

Data: 2026-12-03 · Status: aprovado pelo autor do projeto (protótipos visuais revisados na conversa)

## Intenção

Trocar o mapa estático (SVG) da página inicial por um mapa clicável sobre imagem de satélite, no estilo do
painel ClimaRJ (nchnogueira.github.io/clima-rj-inmet). Clicar num dos 8 municípios estudados abre uma janela
centralizada com as séries temporais que hoje ficam na aba "Séries temporais e CSV". Essa aba deixa de existir.

## Decisões aprovadas

- **Layout: Modelo C.** O mapa ocupa a largura toda da página inicial, logo abaixo da capa. O clique num
  município abre uma janela centralizada (`st.dialog`), com o fundo escurecido e o **✕ no topo** para fechar
  (também fecha com Esc ou clique fora). O conteúdo rola dentro da janela, e o cabeçalho com o ✕ fica fixo.
- **Mapa:** Leaflet via `folium` + `streamlit-folium`. A camada padrão é o satélite Esri World Imagery, e um
  seletor de camadas oferece "Satélite" e "Topográfico". Os 8 municípios aparecem em amarelo com o nome fixo
  sobre eles, o último clicado em azul, e o limite da Paraíba como uma linha branca tracejada.
- **Conteúdo da janela** (igual ao da aba antiga):
  1. Chuva por ano (CHIRPS): gráfico, "Últimos meses" e botão de CSV, lado a lado.
  2. Temperatura média por ano (ERA5-Land): no mesmo arranjo.
  3. **Chuva e temperatura juntas: um gráfico só, com dois eixos Y** (chuva à esquerda, temperatura à
     direita), como era antes da mudança de visual, nas cores do site.
- **Botão da predição** ("Ver a predição de chuva para [município]", com a linha "Próximos 24 meses com o
  modelo SARIMA"), que leva à página de predição com o município já escolhido:
  - **Posição:** no computador, fica no cabeçalho amarelo da janela, entre o título e o ✕, e não rola com o
    conteúdo. No celular (até 640 px), fica no topo do conteúdo, logo abaixo do cabeçalho.
  - **Visual:** fundo preto, texto em amarelo, seta num quadrado amarelo, fonte Atkinson Hyperlegible em negrito.
  - **Animação 6 ("Onda de radar"), lenta e discreta:** dois anéis pretos finos saem do botão, um atrás do outro,
    crescem cerca de 10 px e somem, em ciclo de 4 s (o segundo anel começa 2 s depois). Fica parado para quem
    pede menos movimento (`prefers-reduced-motion`). Substituiu a animação 5 ("Batimento") em 03/12/2026.
- **Menu:** fica só "Página inicial" e "Predição climática". Os cartões azul e vermelho ao lado do mapa saem.

## Decisões do implementador (podem ser revistas)

- Os dados do Earth Engine passam para um módulo `dados.py`, com cache por município (`st.cache_data`).
  O primeiro clique em cada município demora alguns segundos. Os seguintes abrem na hora.
- A página de predição lê `?municipio=` da URL para já abrir no município vindo da janela.
- A inicialização do Earth Engine não quebra mais quando não existe `secrets.toml` (rodando localmente).
- A legenda do mapa fica abaixo dele, como no protótipo.

## Fora do escopo

- Alterar o cálculo do SARIMA ou o conteúdo da página de predição (além de aceitar o município pela URL).
- Recortes temporais e filtros como os do ClimaRJ.

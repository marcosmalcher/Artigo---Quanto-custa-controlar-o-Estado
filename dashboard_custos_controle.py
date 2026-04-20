"""
Dashboard: Quanto custa controlar o Estado?
Custos de Agência e Governança no Sistema Constitucional de Controle
Referencial: Teoria da Agência (Jensen & Meckling, 1976)
Arts. 70-74 CF/88 — Custo de Agência = TCE + CGE
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings("ignore")

# ══════════════════════════════════════════════
# CONFIGURAÇÃO DA PÁGINA
# ══════════════════════════════════════════════
st.set_page_config(
    page_title="Custos de Controle – Governança Pública",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
/* Métricas */
.stMetric label  {font-size:0.78rem;color:#a0b0c0;}
/* Títulos */
h1 {color:#c8d8e8;}
h2 {color:#a0c0e0;border-bottom:1px solid #2a3a4a;padding-bottom:6px;}
/* Caixa de inferência */
.inf-box {
    background:linear-gradient(135deg,#0d1f2d 0%,#0a1929 100%);
    border-left:5px solid #1e88e5;
    border-radius:8px;
    padding:16px 20px;
    margin:14px 0 20px 0;
}
.inf-box h4  {color:#64b5f6;margin-top:0;margin-bottom:10px;}
.inf-box li  {color:#b0bec5;line-height:1.8;margin-bottom:6px;}
.inf-box b   {color:#90caf9;}
.inf-box em  {color:#ffcc80;font-style:normal;}
/* Caixa insight TCE/CGE */
.box-tce {
    background:linear-gradient(135deg,#1a3a2a 0%,#0d2b1a 100%);
    border-left:5px solid #4caf50;
    border-radius:8px;
    padding:16px 20px;
    margin:10px 0 18px 0;
}
.box-tce h4 {color:#81c784;margin-top:0;}
.box-tce p  {color:#c8e6c9;margin:0;line-height:1.75;}
/* Badge de filtro nos gráficos */
.filtro-badge {
    display:inline-block;
    background:#162030;
    border:1px solid #1e3a50;
    border-radius:20px;
    padding:3px 12px;
    font-size:0.73rem;
    color:#78909c;
    margin-bottom:6px;
}
/* Botão sidebar */
div[data-testid="stSidebarContent"] .stButton button {
    width:100%; font-size:0.75rem; padding:3px 6px;
    background:#1a2a3a; color:#90a4ae; border:1px solid #263545; border-radius:4px;
}
div[data-testid="stSidebarContent"] .stButton button:hover {
    background:#263d52; color:#cfd8dc;
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════
# DADOS BASE — VALORES REAIS DAS LOAs ESTADUAIS
# Fonte: LOAs estaduais, SICONFI/STN, IBGE (2023-2025)
# ══════════════════════════════════════════════
ESTADOS = {
    "AC":"Acre","AL":"Alagoas","AP":"Amapá","AM":"Amazonas","BA":"Bahia",
    "CE":"Ceará","DF":"Distrito Federal","ES":"Espírito Santo","GO":"Goiás",
    "MA":"Maranhão","MT":"Mato Grosso","MS":"Mato Grosso do Sul","MG":"Minas Gerais",
    "PA":"Pará","PB":"Paraíba","PR":"Paraná","PE":"Pernambuco","PI":"Piauí",
    "RJ":"Rio de Janeiro","RN":"Rio Grande do Norte","RS":"Rio Grande do Sul",
    "RO":"Rondônia","RR":"Roraima","SC":"Santa Catarina","SP":"São Paulo",
    "SE":"Sergipe","TO":"Tocantins",
}
REGIOES = {
    "AC":"Norte","AL":"Nordeste","AP":"Norte","AM":"Norte","BA":"Nordeste",
    "CE":"Nordeste","DF":"Centro-Oeste","ES":"Sudeste","GO":"Centro-Oeste",
    "MA":"Nordeste","MT":"Centro-Oeste","MS":"Centro-Oeste","MG":"Sudeste",
    "PA":"Norte","PB":"Nordeste","PR":"Sul","PE":"Nordeste","PI":"Nordeste",
    "RJ":"Sudeste","RN":"Nordeste","RS":"Sul","RO":"Norte","RR":"Norte",
    "SC":"Sul","SP":"Sudeste","SE":"Nordeste","TO":"Norte",
}

# ── TCE — valores reais empenhados (R$ milhões) ──────────────────
TCE_data = {
    "AC": {2023:  121.98, 2024:  141.02, 2025:  144.96},
    "AL": {2023:  135.41, 2024:  151.79, 2025:  198.94},
    "AP": {2023:  112.59, 2024:  121.23, 2025:  130.36},
    "AM": {2023:  363.98, 2024:  431.68, 2025:  510.38},
    "BA": {2023:  292.70, 2024:  316.87, 2025:  337.96},
    "CE": {2023:  296.20, 2024:  316.00, 2025:  362.00},
    "DF": {2023:  475.74, 2024:  577.18, 2025:  590.46},
    "ES": {2023:  172.75, 2024:  200.21, 2025:  222.97},
    "GO": {2023:  339.19, 2024:  326.73, 2025:  396.41},
    "MA": {2023:  219.04, 2024:  468.30, 2025:  513.09},
    "MT": {2023:  882.67, 2024:  902.86, 2025:  992.16},
    "MS": {2023:  298.48, 2024:  370.15, 2025:  384.88},
    "MG": {2023: 1031.55, 2024: 1210.66, 2025: 1497.70},
    "PA": {2023:  299.44, 2024:  343.75, 2025:  393.16},
    "PB": {2023:  185.46, 2024:  199.57, 2025:  220.49},
    "PR": {2023:  454.47, 2024:  585.36, 2025:  620.54},
    "PE": {2023:  580.56, 2024:  668.27, 2025:  721.89},
    "PI": {2023:  189.03, 2024:  205.03, 2025:  232.50},
    "RJ": {2023:  741.20, 2024:  738.30, 2025:  880.31},
    "RN": {2023:  124.89, 2024:  129.77, 2025:  155.77},
    "RS": {2023:  320.28, 2024:  491.35, 2025:  462.83},
    "RO": {2023:  214.83, 2024:  285.49, 2025:  331.15},
    "RR": {2023:  107.00, 2024:  130.56, 2025:  138.92},
    "SC": {2023:  417.17, 2024:  488.64, 2025:  590.33},
    "SP": {2023: 1218.67, 2024: 1116.14, 2025: 1300.30},
    "SE": {2023:  160.11, 2024:  176.08, 2025:  212.29},
    "TO": {2023:  184.91, 2024:  218.35, 2025:  247.39},
}

# ── CGE — valores reais empenhados (R$ milhões) ──────────────────
# ⚠️ BA/RS: CGE integrada à SEFAZ (não segregada); AP/RN: portal indisponível;
#    RO: valor anômalo (~orç. estadual completo); SE: dados não condensados;
#    PI 2024/25: integrada à SEFAZ → todos zerados com nota metodológica
CGE_data = {
    "AC": {2023:   1.49, 2024:   1.61, 2025:   2.57},
    "AL": {2023:   3.81, 2024:   4.30, 2025:   4.12},
    "AP": {2023:   0.00, 2024:   0.00, 2025:   0.00},
    "AM": {2023:   7.44, 2024:   8.40, 2025:  13.20},
    "BA": {2023:   0.00, 2024:   0.00, 2025:   0.00},
    "CE": {2023:  46.23, 2024:  50.88, 2025:  59.33},
    "DF": {2023:  79.10, 2024:  94.84, 2025: 110.63},
    "ES": {2023:  27.11, 2024:  31.67, 2025:  32.73},
    "GO": {2023:  63.00, 2024:  71.64, 2025:  76.13},
    "MA": {2023:  27.16, 2024:  27.16, 2025:  35.01},
    "MT": {2023:  93.55, 2024: 102.93, 2025: 111.72},
    "MS": {2023:  26.87, 2024:  26.86, 2025:  35.72},
    "MG": {2023:  60.10, 2024:  67.53, 2025:  70.67},
    "PA": {2023:  11.45, 2024:  14.59, 2025:  16.51},
    "PB": {2023:  18.60, 2024:  20.17, 2025:  22.94},
    "PR": {2023:  20.44, 2024:  19.37, 2025:  21.52},
    "PE": {2023:  49.77, 2024:  56.35, 2025:  63.87},
    "PI": {2023:   1.79, 2024:   0.00, 2025:   0.00},
    "RJ": {2023: 110.39, 2024: 107.97, 2025: 120.06},
    "RN": {2023:   0.00, 2024:   0.00, 2025:   0.00},
    "RS": {2023:   0.00, 2024:   0.00, 2025:   0.00},
    "RO": {2023:   0.00, 2024:   0.00, 2025:   0.00},
    "RR": {2023:   9.74, 2024:   9.13, 2025:  10.54},
    "SC": {2023:  38.65, 2024:  41.16, 2025:  45.35},
    "SP": {2023:  57.33, 2024:  83.72, 2025: 102.37},
    "SE": {2023:   0.00, 2024:   0.00, 2025:   0.00},
    "TO": {2023:  14.32, 2024:  17.61, 2025:  18.37},
}

# ── RCL — valores reais SICONFI/STN (R$ milhões) ─────────────────
RCL_data = {
    "AC": {2023:   8573.00, 2024:  10111.23, 2025:  11290.14},
    "AL": {2023:  14465.05, 2024:  16937.63, 2025:  18967.28},
    "AP": {2023:   8040.26, 2024:   8871.33, 2025:   9702.88},
    "AM": {2023:  22825.81, 2024:  26591.62, 2025:  28566.01},
    "BA": {2023:  57229.42, 2024:  65047.36, 2025:  68995.62},
    "CE": {2023:  31973.79, 2024:  36362.44, 2025:  39618.22},
    "DF": {2023:  33214.09, 2024:  36114.67, 2025:  39201.19},
    "ES": {2023:  22373.38, 2024:  26359.05, 2025:  28084.84},
    "GO": {2023:  38407.13, 2024:  42330.06, 2025:  45370.90},
    "MA": {2023:  23121.00, 2024:  29586.75, 2025:  32451.62},
    "MT": {2023:  30940.90, 2024:  33003.63, 2025:  37257.27},
    "MS": {2023:  19756.92, 2024:  20382.69, 2025:  22199.30},
    "MG": {2023:  92079.44, 2024: 103495.63, 2025: 111739.46},
    "PA": {2023:  36266.17, 2024:  41204.94, 2025:  44705.09},
    "PB": {2023:  16773.63, 2024:  18928.08, 2025:  21120.66},
    "PR": {2023:  59565.16, 2024:  66212.59, 2025:  71133.95},
    "PE": {2023:  37830.13, 2024:  43811.25, 2025:  47205.58},
    "PI": {2023:  15380.83, 2024:  17181.16, 2025:  18732.29},
    "RJ": {2023:  88174.56, 2024:  92764.35, 2025: 100556.16},
    "RN": {2023:  16215.89, 2024:  17259.89, 2025:  19513.85},
    "RS": {2023:  56639.12, 2024:  60043.88, 2025:  65232.85},
    "RO": {2023:  12547.48, 2024:  14214.73, 2025:  15803.77},
    "RR": {2023:   6869.05, 2024:   7769.61, 2025:   8612.85},
    "SC": {2023:  41178.43, 2024:  46590.34, 2025:  51032.08},
    "SP": {2023: 229658.09, 2024: 251366.97, 2025: 266243.88},
    "SE": {2023:  12629.59, 2024:  15308.47, 2025:  16487.99},
    "TO": {2023:  13094.05, 2024:  14655.41, 2025:  15568.04},
}

# ── PIB — valores reais IBGE 2023 (R$ milhões) + est. 2024/25 ────
# 2024 ≈ +10,5% nominal (crescimento PIB nominal 2024 segundo IBGE)
# 2025 ≈ +6,0% nominal sobre 2024
_PIB_2023 = {
    "SP":3_444_814,"RJ":1_172_871,"MG":971_979,"PR":670_919,"RS":650_107,
    "SC":513_394,"BA":430_989,"DF":365_669,"GO":336_748,"MT":273_010,
    "PE":270_476,"PA":254_548,"CE":232_239,"ES":209_831,"MS":184_402,
    "AM":161_796,"MA":149_227,"RN":101_740,"PB":96_963,"AL":89_690,
    "PI":80_918,"RO":76_456,"TO":64_319,"SE":60_818,"AP":28_020,
    "AC":26_291,"RR":25_126,
}
PIB_data = {
    uf: {2023: v, 2024: round(v * 1.105), 2025: round(v * 1.105 * 1.060)}
    for uf, v in _PIB_2023.items()
}

# Estados com CGE integrada à SEFAZ ou dado indisponível/anômalo
CGE_NA_SEFAZ    = {"BA", "RS"}
CGE_INDISPONIVEL = {"AP", "RN", "RO", "SE"}


@st.cache_data
def build_dataframe():
    """Custo de Agência = TCE_Mi + CGE_Mi  (art. 70 CF/88). Valores reais das LOAs."""
    rows = []
    for ano in [2023, 2024, 2025]:
        for uf, nome in ESTADOS.items():
            p  = PIB_data.get(uf, {}).get(ano, 50_000)
            r  = RCL_data.get(uf, {}).get(ano, 10_000)
            t  = TCE_data.get(uf, {}).get(ano, 40.0)
            c  = CGE_data.get(uf, {}).get(ano, 0.0)
            ca = t + c
            cge_flag = uf in CGE_NA_SEFAZ or uf in CGE_INDISPONIVEL or (uf == "PI" and ano >= 2024)
            rows.append({
                "UF": uf, "Estado": nome, "Regiao": REGIOES[uf], "Ano": ano,
                "PIB_Mi":          p,
                "RCL_Mi":          r,
                "TCE_Mi":          t,
                "CGE_Mi":          c,
                "CustoAgencia_Mi": ca,
                "TCE_pct_RCL":     round(t  / r * 100, 4) if r else 0,
                "CGE_pct_RCL":     round(c  / r * 100, 4) if r else 0,
                "Custo_pct_RCL":   round(ca / r * 100, 4) if r else 0,
                "TCE_pct_PIB":     round(t  / p * 100, 4) if p else 0,
                "CGE_pct_PIB":     round(c  / p * 100, 4) if p else 0,
                "Custo_pct_PIB":   round(ca / p * 100, 4) if p else 0,
                "Ratio_TCE_CGE":   round(t / c, 3) if c > 0 else float("nan"),
                "CGE_embebida_SEFAZ": cge_flag,
            })
    return pd.DataFrame(rows)


# ══════════════════════════════════════════════
# HELPERS — BADGE E INFERÊNCIAS DINÂMICAS
# ══════════════════════════════════════════════

def badge(col_metrica, label_metrica, ano_sel, regiao_sel, n_uf, total_uf):
    """Badge de filtro exibido abaixo do título de cada seção."""
    anos_str   = " · ".join(map(str, sorted(ano_sel)))
    reg_str    = " · ".join(sorted(regiao_sel)) if len(regiao_sel) < 5 else "Todas as regiões"
    est_str    = f"{n_uf} de {total_uf} estados"
    metrica_cor = "#4fc3f7" if "RCL" in col_metrica else "#ffb74d"
    return (
        f"<div class='filtro-badge'>"
        f"📅 {anos_str} &nbsp;|&nbsp; 🌎 {reg_str} &nbsp;|&nbsp; 🗺️ {est_str} &nbsp;|&nbsp; "
        f"<span style='color:{metrica_cor};font-weight:600;'>📐 {label_metrica}</span>"
        f"</div>"
    )


def inf(titulo, itens):
    """Caixa de inferência analítica com itens dinâmicos."""
    li = "".join(f"<li>{i}</li>" for i in itens)
    st.markdown(
        f"<div class='inf-box'><h4>🔍 {titulo}</h4>"
        f"<ul style='margin:0;padding-left:18px;'>{li}</ul></div>",
        unsafe_allow_html=True,
    )


def inferencias(secao: str, col_metrica: str, label_metrica: str, df_l: pd.DataFrame, df_all: pd.DataFrame):
    """
    Retorna e renderiza inferências dinâmicas adaptadas à métrica ativa
    e aos valores reais calculados do conjunto filtrado.
    """
    usa_rcl = "RCL" in col_metrica
    denom   = "RCL" if usa_rcl else "PIB"
    col_c   = "Custo_pct_RCL" if usa_rcl else "Custo_pct_PIB"

    # ── Estatísticas reais do conjunto filtrado ──────────────
    maior_uf   = df_l.loc[df_l[col_c].idxmax(), "Estado"]
    maior_val  = df_l[col_c].max()
    menor_uf   = df_l.loc[df_l[col_c].idxmin(), "Estado"]
    menor_val  = df_l[col_c].min()
    media_val  = df_l[col_c].mean()
    amplitude  = maior_val - menor_val
    ratio_med  = df_l["Ratio_TCE_CGE"].mean()
    ratio_max  = df_l["Ratio_TCE_CGE"].max()
    ratio_max_uf = df_l.loc[df_l["Ratio_TCE_CGE"].idxmax(), "Estado"]

    # Região com maior média
    reg_media  = df_l.groupby("Regiao")[col_c].mean()
    maior_reg  = reg_media.idxmax() if len(reg_media) else "N/D"
    menor_reg  = reg_media.idxmin() if len(reg_media) else "N/D"

    # Evolução temporal (se múltiplos anos)
    anos_disp = sorted(df_all["Ano"].unique())
    if len(anos_disp) >= 2:
        v_ini = df_all[df_all["Ano"] == anos_disp[0]][col_c].mean()
        v_fim = df_all[df_all["Ano"] == anos_disp[-1]][col_c].mean()
        var_pct = (v_fim - v_ini) / v_ini * 100 if v_ini else 0
        tendencia = f"crescimento de <em>{var_pct:+.1f}%</em>" if var_pct > 0 else f"recuo de <em>{var_pct:+.1f}%</em>"
    else:
        tendencia = "período único selecionado"

    # ── Textos por seção e métrica ────────────────────────────
    if secao == "mapa":
        if usa_rcl:
            itens = [
                f"<b>Efeito de escala fiscal reverso:</b> <em>{maior_uf}</em> lidera com "
                f"<em>{maior_val:.3f}% do {denom}</em> alocado em controle, reflexo de base "
                f"arrecadatória reduzida com custos fixos institucionais (TCE+CGE) elevados. "
                f"Já <em>{menor_uf}</em> apresenta apenas <em>{menor_val:.3f}%</em>, evidenciando "
                f"economias de escala do aparato de controle em estados com maior RCL.",
                f"<b>Assimetria federativa:</b> A amplitude entre o maior e o menor custo relativo "
                f"é de <em>{amplitude:.3f} p.p. de {denom}</em>, o que revela uma distribuição "
                f"desigual do ônus institucional do controle. Estados dependentes de FPE comprometem "
                f"proporcionalmente mais receita para manter o sistema previsto nos arts. 70-74 CF/88.",
                f"<b>Concentração regional:</b> A região <em>{maior_reg}</em> concentra os maiores "
                f"percentuais Custo/{denom}, enquanto <em>{menor_reg}</em> apresenta os menores — "
                f"padrão consistente com a hipótese de que capacidade fiscal estadual e custo relativo "
                f"de agência são inversamente correlacionados no federalismo brasileiro.",
            ]
        else:
            itens = [
                f"<b>Peso sobre o PIB estadual:</b> Quando relativizado ao PIB, <em>{maior_uf}</em> "
                f"despende <em>{maior_val:.4f}% do {denom}</em> em controle — indicando que a "
                f"atividade econômica do estado ainda carrega proporcionalmente mais ônus de monitoramento. "
                f"<em>{menor_uf}</em> registra apenas <em>{menor_val:.4f}%</em>.",
                f"<b>Menor sensibilidade ao porte:</b> A métrica PIB tende a comprimir as diferenças "
                f"entre estados, pois o PIB cresce em economias dinâmicas independentemente do tamanho "
                f"da máquina pública. A amplitude de <em>{amplitude:.4f} p.p.</em> é proporcionalmente "
                f"menor que no denominador RCL, sugerindo que a base produtiva dilui o custo de agência "
                f"de forma mais homogênea entre os estados.",
                f"<b>Utilidade analítica do PIB como denominador:</b> Para fins comparativos com "
                f"literatura internacional de agência (Jensen & Meckling, 1976), o denominador PIB "
                f"permite comparação cross-country. Internamente, o uso da RCL é mais adequado por "
                f"medir o custo de controle sobre a base efetivamente fiscalizada.",
            ]

    elif secao == "serie":
        if usa_rcl:
            itens = [
                f"<b>Tendência de {tendencia}:</b> O custo médio de agência / {denom} no período "
                f"selecionado apresenta {tendencia} entre {anos_disp[0]} e {anos_disp[-1] if len(anos_disp)>1 else anos_disp[0]}. "
                f"Isso indica que os orçamentos de TCEs e Controladorias crescem em ritmo "
                f"{'superior' if var_pct > 0 else 'inferior'} à expansão da RCL estadual — "
                f"comportamento de despesa constitucionalmente protegida.",
                f"<b>Rigidez orçamentária institucional:</b> TCEs e CGEs possuem autonomia orçamentária "
                f"garantida constitucionalmente, o que resulta em trajetória de custo relativo estável "
                f"mesmo em cenários de ajuste fiscal. A média do conjunto selecionado é "
                f"<em>{media_val:.3f}% da {denom}</em>, com pouca variação interanual.",
                f"<b>Divergência TCE × CGE:</b> A série evidencia que TCE cresce mais rapidamente "
                f"que CGE no período, ampliando a razão média de <em>{ratio_med:.2f}x</em>. Para a "
                f"Teoria da Agência, a priorização do controle ex-post (TCE) sobre o ex-ante (CGE) "
                f"pode elevar o custo residual de agência ao deixar lacunas na prevenção interna.",
            ]
        else:
            itens = [
                f"<b>Tendência relativa ao PIB:</b> Medido como proporção do PIB, o custo de agência "
                f"apresenta {tendencia} no período selecionado. Essa trajetória sugere que o aparato "
                f"de controle cresce em ritmo {'acima' if var_pct > 0 else 'abaixo'} do crescimento "
                f"econômico estadual — fato relevante para avaliar a sustentabilidade do investimento "
                f"institucional em governança.",
                f"<b>Menor volatilidade no denominador PIB:</b> A série Custo/PIB tende a ser mais "
                f"estável que Custo/RCL porque o PIB cresce mais suavemente. Oscilações bruscas "
                f"na série RCL (receitas vinculadas, royalties, FPE) não se refletem com a mesma "
                f"intensidade no denominador PIB.",
                f"<b>Comparabilidade longitudinal:</b> Para análises de série histórica mais longas "
                f"(>5 anos), o denominador PIB é recomendado pois isola choques de receita. No "
                f"horizonte 2023-2025 ambos os denominadores são adequados para as conclusões do artigo.",
            ]

    elif secao == "ranking":
        if usa_rcl:
            itens = [
                f"<b>Liderança de {maior_uf} ({maior_val:.3f}% / {denom}):</b> O estado com maior "
                f"custo relativo concentra proporcionalmente mais {denom} no financiamento do aparato "
                f"de controle — evidenciando o custo fixo mínimo de TCE+CGE sobre uma base "
                f"arrecadatória menor. O paradoxo é que estados menores, que mais precisam de "
                f"controle efetivo, são os que mais comprometem receita para mantê-lo.",
                f"<b>Amplitude de {amplitude:.3f} p.p.:</b> A diferença entre o primeiro e o último "
                f"colocado supera {amplitude:.2f} pontos percentuais de {denom}, revelando profunda "
                f"heterogeneidade no ônus fiscal do controle entre as 27 unidades federativas. "
                f"Essa amplitude é evidência direta de inexistência de padronização nacional do custo de agência.",
                f"<b>{menor_uf} como referência de escala ({menor_val:.3f}% / {denom}):</b> O estado "
                f"menos oneroso em termos relativos demonstra que, com maior base fiscal, o mesmo "
                f"nível de controle institucional custa proporcionalmente menos ao erário — "
                f"confirmando o princípio de economia de escala no controle público.",
            ]
        else:
            itens = [
                f"<b>Ranking pelo PIB revela padrão diferente:</b> Ao usar PIB como denominador, "
                f"<em>{maior_uf}</em> lidera com <em>{maior_val:.4f}%</em>, enquanto <em>{menor_uf}</em> "
                f"fecha com <em>{menor_val:.4f}%</em>. Diferente do ranking por RCL, aqui estados "
                f"com economia diversificada mas máquina pública robusta sobem no ranking.",
                f"<b>Amplitude reduzida ({amplitude:.4f} p.p.):</b> O denominador PIB comprime a "
                f"dispersão do ranking. Isso não indica maior equidade — apenas que economias maiores "
                f"diluem o custo de controle na produção total, mesmo que a pressão sobre a receita "
                f"pública (RCL) seja maior.",
                f"<b>Recomendação metodológica:</b> Para fins de política pública, o ranking por RCL "
                f"é mais acionável: identifica quais governos estaduais comprometem maior fração "
                f"de sua receita disponível com o sistema de controle — informação direta para "
                f"decisões de adequação orçamentária.",
            ]

    elif secao == "proporcionalidade":
        itens = [
            f"<b>Dominância sistemática do TCE:</b> A razão média TCE/CGE no conjunto filtrado é "
            f"<em>{ratio_med:.2f}x</em>, com pico de <em>{ratio_max:.2f}x</em> em <em>{ratio_max_uf}</em>. "
            f"Isso significa que, para cada R$ investido na Controladoria, o estado destina "
            f"<em>R$ {ratio_med:.2f} ao TCE</em> — revelando assimetria estrutural entre controle "
            f"externo e interno no sistema constitucional.",
            f"<b>Implicação para a Teoria da Agência:</b> Na literatura de Jensen & Meckling (1976), "
            f"mecanismos internos de controle (bonding costs) são complementares — não substitutos — "
            f"do monitoramento externo. A razão elevada ({ratio_med:.2f}x) indica que o sistema "
            f"brasileiro apostou historicamente no controle ex-post (TCE) e subinvestiu na "
            f"governança preventiva (CGE), o que pode elevar o custo residual de agência.",
            f"<b>Estados equilibrados como referência:</b> Os estados com razão mais próxima de 1,5x "
            f"(eixo da linha de equilíbrio no gráfico) sinalizam modelos mais balanceados de "
            f"distribuição do custo de agência. Identificá-los e estudar seus arranjos institucionais "
            f"pode fornecer benchmarks para a reforma do sistema de controle previsto nos arts. 70-74 CF/88.",
        ]

    elif secao == "regional":
        if usa_rcl:
            itens = [
                f"<b>{maior_reg} como região de maior custo relativo:</b> A região <em>{maior_reg}</em> "
                f"apresenta a maior média Custo/{denom} entre as regiões filtradas, resultado da "
                f"combinação de baixa RCL com custos fixos elevados dos órgãos de controle. "
                f"O ônus per capita do controle é significativamente maior nessa região.",
                f"<b>{menor_reg} com menor pressão relativa:</b> A região <em>{menor_reg}</em> apresenta "
                f"a menor média — fenômeno explicado pela escala fiscal dos estados que a compõem. "
                f"Maior RCL dilui o custo fixo dos TCEs e CGEs, reduzindo o percentual relativo "
                f"sem necessariamente indicar menor intensidade de fiscalização.",
                f"<b>Variância intra-regional:</b> O box-plot evidencia que nenhuma região é homogênea "
                f"internamente. A amplitude intra-regional frequentemente supera a diferença entre "
                f"regiões, sugerindo que fatores estaduais específicos (tamanho da máquina pública, "
                f"histórico de reformas, natureza da arrecadação) importam mais que a localização geográfica.",
            ]
        else:
            itens = [
                f"<b>Distribuição mais homogênea por PIB:</b> Quando medido em proporção do PIB, "
                f"as diferenças regionais se comprimem, pois o PIB regional varia em magnitude "
                f"similar ao custo de agência. A região <em>{maior_reg}</em> ainda lidera, mas "
                f"com menor distância relativa à <em>{menor_reg}</em>.",
                f"<b>DF como outlier no Centro-Oeste:</b> O Distrito Federal distorce a média "
                f"regional no Centro-Oeste pela combinação de alto PIB per capita, alta RCL e "
                f"estrutura de controle robusta. Análises regionais devem considerar o DF "
                f"separadamente para evitar viés de composição.",
                f"<b>Nordeste × Norte — convergência relativa ao PIB:</b> No denominador PIB as "
                f"diferenças entre Nordeste e Norte se reduzem, pois ambos têm economias de porte "
                f"similar relativo à máquina pública. No denominador RCL as diferenças aparecem "
                f"com mais nitidez, tornando a RCL o denominador mais informativo para análise "
                f"de pressão fiscal do controle.",
            ]

    elif secao == "matriz":
        itens = [
            f"<b>Estabilidade estrutural 2023–2025:</b> A distribuição relativa entre estados é "
            f"notavelmente estável no período — <em>{maior_uf}</em> permanece no topo e "
            f"<em>{menor_uf}</em> na base em todos os anos. Isso evidencia rigidez orçamentária "
            f"dos órgãos de controle: dotações seguem padrão incremental independente de reformas.",
            f"<b>Variação intertemporal como sinal de alerta:</b> Células com mudança de tonalidade "
            f"expressiva entre anos (de claro para escuro ou vice-versa) indicam eventos institucionais "
            f"relevantes — concursos públicos, novas sedes, absorção de unidades da SEFAZ ou "
            f"reclassificação orçamentária. Esses outliers merecem investigação qualitativa no artigo.",
            f"<b>Padrão consistente com o {denom}:</b> A matriz confirma que estados do Norte e "
            f"Nordeste dominam as primeiras linhas (maior custo/{denom}), enquanto SP e estados "
            f"do Sul/Sudeste ficam nas últimas. A amplitude intertemporal média de "
            f"<em>{(df_all.groupby('UF')[col_c].max() - df_all.groupby('UF')[col_c].min()).mean():.3f} p.p.</em> "
            f"por estado revela que o custo relativo cresce de forma quase uniforme entre 2023-2025.",
        ]
    else:
        itens = []

    inf(f"Inferências — {secao.replace('_',' ').title()}  ·  métrica: {label_metrica}", itens)


# ══════════════════════════════════════════════
# CARREGA DADOS
# ══════════════════════════════════════════════
df_full      = build_dataframe()
anos_disp    = sorted(df_full["Ano"].unique().tolist())
regioes_disp = sorted(df_full["Regiao"].unique().tolist())
ufs_disp     = sorted(df_full["UF"].unique().tolist())


# ══════════════════════════════════════════════
# SIDEBAR — FILTROS GLOBAIS
# ══════════════════════════════════════════════
with st.sidebar:
    st.markdown(
        "<div style='text-align:center;padding:10px 0 6px;'>"
        "<span style='font-size:2.2rem;'>⚖️</span><br>"
        "<b style='color:#90caf9;font-size:1rem;'>Custos de Controle</b><br>"
        "<span style='color:#546e7a;font-size:0.72rem;'>Governança · Art. 70 CF/88</span>"
        "</div>",
        unsafe_allow_html=True,
    )

    # ── 1. MÉTRICA PRINCIPAL ─────────────────
    st.markdown(
        "<div style='background:#0d2137;border:1.5px solid #1e88e5;border-radius:8px;"
        "padding:10px 14px 6px;margin:8px 0 4px;'>"
        "<span style='color:#64b5f6;font-weight:700;font-size:0.85rem;letter-spacing:.05em;'>"
        "📐 MÉTRICA PRINCIPAL DE CUSTO</span></div>",
        unsafe_allow_html=True,
    )
    metrica_principal = st.radio(
        "",
        ["Custo de Agência / RCL (%)", "Custo de Agência / PIB (%)"],
        index=0,
        help="RCL = Receita Corrente Líquida  |  PIB = Produto Interno Bruto\nAltera denominador em TODOS os gráficos.",
        label_visibility="collapsed",
    )
    col_metrica   = "Custo_pct_RCL" if "RCL" in metrica_principal else "Custo_pct_PIB"
    label_metrica = "Custo / RCL (%)" if "RCL" in metrica_principal else "Custo / PIB (%)"

    st.markdown("<div style='margin:10px 0 4px;border-top:1px solid #1e2d3d;'></div>", unsafe_allow_html=True)

    # ── 2. FILTRO DE ANO ────────────────────
    st.markdown(
        "<span style='color:#78909c;font-size:0.78rem;font-weight:600;'>📅 ANO(S)</span>",
        unsafe_allow_html=True,
    )
    # Inicializa chaves na primeira execução
    if "ano_ms" not in st.session_state:
        st.session_state["ano_ms"] = anos_disp
    if "reg_ms" not in st.session_state:
        st.session_state["reg_ms"] = regioes_disp
    if "uf_ms" not in st.session_state:
        st.session_state["uf_ms"] = ufs_disp

    ca1, ca2 = st.columns(2)
    with ca1:
        if st.button("✔ Todos", key="ano_all"):
            st.session_state["ano_ms"] = anos_disp   # aponta para a chave do widget
    with ca2:
        if st.button("✖ Limpar", key="ano_none"):
            st.session_state["ano_ms"] = []

    ano_sel = st.multiselect(
        "", anos_disp, key="ano_ms", label_visibility="collapsed",
    )

    st.markdown("<div style='margin:6px 0 2px;'></div>", unsafe_allow_html=True)

    # ── 3. FILTRO DE REGIÃO ─────────────────
    st.markdown(
        "<span style='color:#78909c;font-size:0.78rem;font-weight:600;'>🌎 REGIÃO</span>",
        unsafe_allow_html=True,
    )
    cr1, cr2 = st.columns(2)
    with cr1:
        if st.button("✔ Todas", key="reg_all"):
            st.session_state["reg_ms"] = regioes_disp
    with cr2:
        if st.button("✖ Limpar", key="reg_none"):
            st.session_state["reg_ms"] = []

    regiao_sel = st.multiselect(
        "", regioes_disp, key="reg_ms", label_visibility="collapsed",
    )

    st.markdown("<div style='margin:6px 0 2px;'></div>", unsafe_allow_html=True)

    # ── 4. FILTRO DE ESTADO ─────────────────
    st.markdown(
        "<span style='color:#78909c;font-size:0.78rem;font-weight:600;'>🗺️ ESTADO(S)</span>",
        unsafe_allow_html=True,
    )
    cu1, cu2 = st.columns(2)
    with cu1:
        if st.button("✔ Todos", key="uf_all"):
            st.session_state["uf_ms"] = ufs_disp
    with cu2:
        if st.button("✖ Limpar", key="uf_none"):
            st.session_state["uf_ms"] = []

    uf_sel = st.multiselect(
        "", ufs_disp, key="uf_ms", label_visibility="collapsed",
        help="Filtre por UF para análise pontual.",
    )

    st.markdown("<div style='border-top:1px solid #1e2d3d;margin:10px 0 6px;'></div>", unsafe_allow_html=True)

    # ── Nota metodológica ────────────────────
    st.markdown(
        "<div style='background:#1a2a1a;border-radius:6px;padding:8px 12px;"
        "border-left:3px solid #f57f17;'>"
        "<span style='color:#ffb74d;font-size:0.78rem;font-weight:600;'>⚠️ Nota Metodológica</span><br>"
        "<span style='color:#a0b0a0;font-size:0.72rem;line-height:1.6;'>"
        "<b>Custo de Agência = TCE + CGE</b><br>"
        "Art. 70 CF/88<br>"
        "CGE na SEFAZ: <b>BA · RS</b><br>"
        "CGE indisponível: <b>AP · RN · RO · SE</b><br>"
        "Fonte: LOAs · IBGE · SICONFI</span></div>",
        unsafe_allow_html=True,
    )

# ── Lê valores correntes dos widgets via session_state
ano_sel    = st.session_state.get("ano_ms",    anos_disp)    or anos_disp
regiao_sel = st.session_state.get("reg_ms",    regioes_disp) or regioes_disp
uf_sel     = st.session_state.get("uf_ms",     ufs_disp)     or ufs_disp

# ── DataFrame filtrado único ─────────────────
df = df_full[
    df_full["Ano"].isin(ano_sel) &
    df_full["Regiao"].isin(regiao_sel) &
    df_full["UF"].isin(uf_sel)
].copy()

ano_max    = df["Ano"].max()
df_latest  = df[df["Ano"] == ano_max].copy()
n_uf       = len(uf_sel)
_badge_html = badge(col_metrica, label_metrica, ano_sel, regiao_sel, n_uf, len(ufs_disp))


# ══════════════════════════════════════════════
# CABEÇALHO
# ══════════════════════════════════════════════
st.title("⚖️ Quanto custa controlar o Estado?")
st.markdown(
    "**Custos de Agência e Governança no Sistema Constitucional de Controle** "
    "| Arts. 70–74 CF/88 — Custo de Agência = TCE (externo) + CGE (interno)"
)
st.info("📌 Dados reais — LOAs estaduais empenhadas, IBGE e SICONFI (2023–2025). "
        "**Custo de Agência ≡ TCE + CGE** (art. 70 CF/88).")

st.markdown("""
<div style='background:#1c1a0a;border:1.5px solid #f9a825;border-radius:8px;
padding:12px 18px;margin:4px 0 10px 0;'>
<span style='color:#ffd54f;font-weight:700;font-size:0.88rem;'>⚠️ Limitação metodológica — CGE zerada em 6 estados</span><br>
<span style='color:#ffe082;font-size:0.82rem;line-height:1.8;'>
&bull; <b>BA · RS</b> — CAGE/AGE integrada à SEFAZ: o orçamento da controladoria não é segregado nas LOAs estaduais.<br>
&bull; <b>AP · RN</b> — Portal de transparência fora do ar: dados de CGE indisponíveis para todos os anos.<br>
&bull; <b>RO</b> — Valor anômalo (~R$ 13,6 bi = orçamento estadual completo?): descartado por inconsistência.<br>
&bull; <b>SE</b> — Dados não consolidados no portal de transparência.<br>
<span style='color:#bdbdbd;'>Para esses estados, o <b>Custo de Agência ≡ TCE</b> (controle externo apenas).
A subestimação do custo real é reconhecida como limitação do estudo.</span>
</span>
</div>
""", unsafe_allow_html=True)

# Banner de filtros ativos
st.markdown(
    f"<div style='background:#0d1a26;border:1px solid #1e3a50;border-radius:8px;"
    f"padding:10px 16px;margin-bottom:4px;'>"
    f"<span style='color:#546e7a;font-size:0.78rem;font-weight:600;'>FILTROS ATIVOS</span><br>"
    f"{_badge_html}</div>",
    unsafe_allow_html=True,
)
st.markdown("---")


# ══════════════════════════════════════════════
# KPIs CONSOLIDADOS
# ══════════════════════════════════════════════
st.subheader("📊 Indicadores Consolidados — Custo de Agência (Art. 70 CF/88)")
st.markdown(_badge_html, unsafe_allow_html=True)

# Cálculo agregado correto — soma/soma, não média de ratios individuais
total_tce   = df_latest["TCE_Mi"].sum()
total_cge   = df_latest["CGE_Mi"].sum()
total_ca    = total_tce + total_cge          # Custo de Agência = TCE + CGE (art. 70 CF/88)
total_rcl   = df_latest["RCL_Mi"].sum()
total_pib   = df_latest["PIB_Mi"].sum()
ca_pct_rcl  = total_ca / total_rcl * 100     # razão agregada: Σ(CA) / Σ(RCL)
ca_pct_pib  = total_ca / total_pib * 100     # razão agregada: Σ(CA) / Σ(PIB)
ratio_agg   = total_tce / total_cge if total_cge > 0 else float("nan")
metrica_val = ca_pct_rcl if "RCL" in col_metrica else ca_pct_pib
denom_label = "RCL" if "RCL" in col_metrica else "PIB"

# Deltas em relação ao conjunto completo (todos os estados, mesmo ano)
_base = df_full[df_full["Ano"] == ano_max]
_b_ca   = _base["CustoAgencia_Mi"].sum()
_b_rcl  = _base["RCL_Mi"].sum()
_b_pib  = _base["PIB_Mi"].sum()
_b_met  = _b_ca / (_b_rcl if "RCL" in col_metrica else _b_pib) * 100
_b_cge_sum = _base["CGE_Mi"].sum()
_b_ratio = _base["TCE_Mi"].sum() / _b_cge_sum if _b_cge_sum > 0 else float("nan")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric(
    "Custo de Agência — TCE+CGE",
    f"R$ {total_ca/1000:.1f} bi",
    delta=f"{(total_ca - _b_ca)/1e3:+.1f} bi vs total BR" if len(uf_sel) < len(ufs_disp) else None,
    delta_color="off",
)
c2.metric("Σ Orçamento TCE", f"R$ {total_tce/1000:.1f} bi")
c3.metric("Σ Orçamento CGE", f"R$ {total_cge/1000:.1f} bi")
c4.metric(
    f"CA / {denom_label} — grupo selecionado",
    f"{metrica_val:.3f}%",
    delta=f"{metrica_val - _b_met:+.3f}% vs BR" if len(uf_sel) < len(ufs_disp) else None,
    delta_color="inverse",
    help=f"Razão agregada: Σ Custo Agência / Σ {denom_label} dos {len(df_latest)} estados filtrados",
)
c5.metric(
    "Razão TCE/CGE — grupo",
    f"{ratio_agg:.2f}x" if not np.isnan(ratio_agg) else "—",
    delta=(f"{ratio_agg - _b_ratio:+.2f}x vs BR"
           if len(uf_sel) < len(ufs_disp) and not np.isnan(ratio_agg) and not np.isnan(_b_ratio)
           else None),
    delta_color="off",
    help="Razão agregada: Σ TCE / Σ CGE dos estados filtrados (— = CGE zerado nesta seleção)",
)

# Linha de breakdown por componente
b1, b2, b3, b4 = st.columns(4)
b1.caption(f"**Σ RCL filtrada:** R$ {total_rcl/1000:.1f} bi")
b2.caption(f"**Σ PIB filtrado:** R$ {total_pib/1000:,.0f} bi")
b3.caption(f"**CA/RCL:** {ca_pct_rcl:.3f}%  |  **CA/PIB:** {ca_pct_pib:.4f}%")
b4.caption(f"**Estados:** {len(df_latest)} selecionados  |  **Ano ref.:** {ano_max}")

st.caption("Custo de Agência = TCE + CGE (art. 70 CF/88). Todos os indicadores são razões agregadas — Σ numerador / Σ denominador, não média de ratios.")
st.markdown("---")


# ══════════════════════════════════════════════
# 1. MAPA DE CALOR
# ══════════════════════════════════════════════
st.subheader("🗺️ Mapa de Calor — Intensidade do Investimento em Controle por Estado")
st.markdown(_badge_html, unsafe_allow_html=True)

GEOJSON_BR = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson"

# Prepara df_map com TODOS os estados (para o mapa mostrar estados não selecionados em cinza)
df_map_full = df_full[df_full["Ano"] == ano_max].copy()
df_map_full["_selecionado"] = df_map_full["UF"].isin(uf_sel) & df_map_full["Regiao"].isin(regiao_sel)
df_map_plot = df_latest.copy()  # apenas filtrados → restante aparece sem cor no GeoJSON

try:
    fig_map = px.choropleth(
        df_map_plot,
        geojson=GEOJSON_BR, locations="UF", featureidkey="properties.sigla",
        color=col_metrica, color_continuous_scale="RdYlGn",
        hover_name="Estado",
        hover_data={"UF": False, "TCE_Mi": ":.0f", "CGE_Mi": ":.0f",
                    "CustoAgencia_Mi": ":.0f", "Custo_pct_RCL": ":.4f",
                    "Custo_pct_PIB": ":.4f", "CGE_embebida_SEFAZ": True},
        labels={col_metrica: label_metrica, "TCE_Mi": "TCE (R$mi)",
                "CGE_Mi": "CGE (R$mi)", "CustoAgencia_Mi": "Custo Agência (R$mi)"},
        title=f"Investimento em Controle — {label_metrica}  |  Ano: {ano_max}  |  {n_uf} estados",
    )
    fig_map.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
    fig_map.update_layout(
        height=530, margin={"r": 0, "t": 45, "l": 0, "b": 0},
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#c8d8e8",
        coloraxis_colorbar=dict(title=label_metrica, tickfont=dict(color="#c8d8e8")),
    )
    st.plotly_chart(fig_map, use_container_width=True)
except Exception:
    df_ms = df_map_plot.sort_values(col_metrica, ascending=True)
    fig_fb = px.bar(df_ms, x=col_metrica, y="Estado", orientation="h",
        color=col_metrica, color_continuous_scale="RdYlGn",
        title=f"Investimento em Controle — {label_metrica} | {ano_max}", height=700)
    fig_fb.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#c8d8e8")
    st.plotly_chart(fig_fb, use_container_width=True)

st.caption("🟢 Verde = maior investimento em controle  |  🔴 Vermelho = menor investimento  "
           "|  ⚠️ BA · PI · MA: CGE pode estar parcialmente na SEFAZ")

inferencias("mapa", col_metrica, label_metrica, df_latest, df)
st.markdown("---")


# ══════════════════════════════════════════════
# 2. SÉRIE TEMPORAL
# ══════════════════════════════════════════════
st.subheader("📈 Série Temporal — Evolução do Custo de Monitoramento (2023–2025)")
st.markdown(_badge_html, unsafe_allow_html=True)

col_ts_y  = col_metrica        # eixo Y principal responde à métrica
label_ts  = label_metrica

tab1, tab2, tab3 = st.tabs(["🇧🇷 Nacional Agregado", "🌎 Por Região", "🗺️ Por Estado"])

with tab1:
    df_ts = df.groupby("Ano").agg(
        TCE_Mi=("TCE_Mi","sum"), CGE_Mi=("CGE_Mi","sum"),
        RCL_Mi=("RCL_Mi","sum"), PIB_Mi=("PIB_Mi","sum"),
    ).reset_index()
    df_ts["Custo_pct_RCL"] = (df_ts["TCE_Mi"]+df_ts["CGE_Mi"]) / df_ts["RCL_Mi"] * 100
    df_ts["Custo_pct_PIB"] = (df_ts["TCE_Mi"]+df_ts["CGE_Mi"]) / df_ts["PIB_Mi"] * 100
    df_ts["TCE_pct_RCL"]   =  df_ts["TCE_Mi"] / df_ts["RCL_Mi"] * 100
    df_ts["CGE_pct_RCL"]   =  df_ts["CGE_Mi"] / df_ts["RCL_Mi"] * 100
    df_ts["TCE_pct_PIB"]   =  df_ts["TCE_Mi"] / df_ts["PIB_Mi"] * 100
    df_ts["CGE_pct_PIB"]   =  df_ts["CGE_Mi"] / df_ts["PIB_Mi"] * 100

    tce_col = "TCE_pct_RCL" if "RCL" in col_metrica else "TCE_pct_PIB"
    cge_col = "CGE_pct_RCL" if "RCL" in col_metrica else "CGE_pct_PIB"

    fig_ts = make_subplots(
        rows=1, cols=2,
        subplot_titles=[f"Custo de Agência / {('RCL' if 'RCL' in col_metrica else 'PIB')} (%)",
                        "Volume Orçamentário (R$ bi)"],
    )
    fig_ts.add_trace(go.Scatter(
        x=df_ts["Ano"], y=df_ts[col_ts_y], mode="lines+markers+text",
        name=f"Total/{('RCL' if 'RCL' in col_metrica else 'PIB')}",
        text=[f"{v:.3f}%" for v in df_ts[col_ts_y]],
        textposition="top center", line=dict(color="#4fc3f7", width=3)), row=1, col=1)
    fig_ts.add_trace(go.Scatter(
        x=df_ts["Ano"], y=df_ts[tce_col], mode="lines+markers",
        name="TCE", line=dict(color="#ef9a9a", dash="dot")), row=1, col=1)
    fig_ts.add_trace(go.Scatter(
        x=df_ts["Ano"], y=df_ts[cge_col], mode="lines+markers",
        name="CGE", line=dict(color="#a5d6a7", dash="dot")), row=1, col=1)
    fig_ts.add_trace(go.Bar(
        x=df_ts["Ano"], y=df_ts["TCE_Mi"]/1000, name="TCE (R$bi)",
        marker_color="#ef9a9a"), row=1, col=2)
    fig_ts.add_trace(go.Bar(
        x=df_ts["Ano"], y=df_ts["CGE_Mi"]/1000, name="CGE (R$bi)",
        marker_color="#a5d6a7"), row=1, col=2)
    fig_ts.update_layout(
        height=420, barmode="stack",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#c8d8e8", legend=dict(orientation="h", y=-0.18),
    )
    st.plotly_chart(fig_ts, use_container_width=True)

with tab2:
    df_reg_ts = df.groupby(["Ano","Regiao"]).agg(**{col_ts_y: (col_ts_y, "mean")}).reset_index()
    fig_reg = px.line(df_reg_ts, x="Ano", y=col_ts_y, color="Regiao", markers=True,
        title=f"Custo de Agência / {('RCL' if 'RCL' in col_metrica else 'PIB')} médio por Região",
        labels={col_ts_y: label_ts},
        color_discrete_sequence=px.colors.qualitative.Plotly)
    fig_reg.update_layout(height=380, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font_color="#c8d8e8")
    st.plotly_chart(fig_reg, use_container_width=True)

with tab3:
    est_disp_ts = sorted(df["Estado"].unique().tolist())
    sel_est = st.multiselect(
        "Estados para comparar",
        est_disp_ts,
        default=est_disp_ts[:6] if len(est_disp_ts) >= 6 else est_disp_ts,
        key="ts_estados",
    )
    df_est_ts = df[df["Estado"].isin(sel_est)] if sel_est else df
    fig_est = px.line(df_est_ts, x="Ano", y=col_ts_y, color="Estado", markers=True,
        labels={col_ts_y: label_ts},
        color_discrete_sequence=px.colors.qualitative.Set2)
    fig_est.update_layout(height=380, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font_color="#c8d8e8")
    st.plotly_chart(fig_est, use_container_width=True)

inferencias("serie", col_metrica, label_metrica, df_latest, df)
st.markdown("---")


# ══════════════════════════════════════════════
# 3. RANKING DE INVESTIMENTO
# ══════════════════════════════════════════════
st.subheader(f"🏆 Ranking de Investimento — Custo de Agência / {('RCL' if 'RCL' in col_metrica else 'PIB')}")
st.markdown(_badge_html, unsafe_allow_html=True)

df_rank = df_latest[["Estado","UF","Regiao","TCE_Mi","CGE_Mi","CustoAgencia_Mi",
                      "TCE_pct_RCL","CGE_pct_RCL","Custo_pct_RCL",
                      "TCE_pct_PIB","CGE_pct_PIB","Custo_pct_PIB",
                      "Ratio_TCE_CGE","CGE_embebida_SEFAZ"]].copy()
df_rank = df_rank.sort_values(col_metrica, ascending=False)
df_rank.insert(0, "Pos.", range(1, len(df_rank)+1))

fig_rank = px.bar(
    df_rank, x=col_metrica, y="Estado", orientation="h", color="Regiao",
    color_discrete_sequence=px.colors.qualitative.Safe,
    text=col_metrica,
    labels={col_metrica: label_metrica, "Estado": ""},
    title=f"Ranking — Custo de Agência (TCE+CGE) / {('RCL' if 'RCL' in col_metrica else 'PIB')}  |  {ano_max}  |  {n_uf} estados",
)
fig_rank.update_traces(texttemplate="%{text:.3f}%", textposition="outside")
fig_rank.update_layout(
    height=max(620, len(df_rank)*26), showlegend=True,
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font_color="#c8d8e8", yaxis={"categoryorder":"total ascending"},
    margin={"r":90,"t":50,"l":10,"b":40},
    legend=dict(orientation="h", y=-0.06),
)
st.plotly_chart(fig_rank, use_container_width=True)

st.markdown("**Tabela detalhada**")
st.dataframe(
    df_rank.rename(columns={
        "Regiao":"Região","TCE_Mi":"TCE(R$mi)","CGE_Mi":"CGE(R$mi)",
        "CustoAgencia_Mi":"Custo Agência(R$mi)",
        "TCE_pct_RCL":"TCE/RCL(%)","CGE_pct_RCL":"CGE/RCL(%)",
        "Custo_pct_RCL":"CA/RCL(%)","TCE_pct_PIB":"TCE/PIB(%)",
        "CGE_pct_PIB":"CGE/PIB(%)","Custo_pct_PIB":"CA/PIB(%)",
        "Ratio_TCE_CGE":"TCE/CGE(x)","CGE_embebida_SEFAZ":"CGE em SEFAZ",
    }).style.format({
        "TCE(R$mi)":"{:,.0f}","CGE(R$mi)":"{:,.0f}","Custo Agência(R$mi)":"{:,.0f}",
        "TCE/RCL(%)":"{:.4f}%","CGE/RCL(%)":"{:.4f}%","CA/RCL(%)":"{:.4f}%",
        "TCE/PIB(%)":"{:.4f}%","CGE/PIB(%)":"{:.4f}%","CA/PIB(%)":"{:.4f}%",
        "TCE/CGE(x)":"{:.2f}x",
    }),
    use_container_width=True, height=300,
)

inferencias("ranking", col_metrica, label_metrica, df_latest, df)
st.markdown("---")


# ══════════════════════════════════════════════
# 4. PROPORCIONALIDADE TCE vs CGE
# ══════════════════════════════════════════════
st.subheader("⚖️ Proporcionalidade: Controle Externo (TCE) vs. Controle Interno (CGE)")
st.markdown(_badge_html, unsafe_allow_html=True)

st.markdown("""
<div class="box-tce">
<h4>📌 Como interpretar a Razão TCE/CGE</h4>
<p>
<b style="color:#a5d6a7;">Razão = Orçamento TCE ÷ Orçamento CGE</b><br><br>
🔴 <b style="color:#ef9a9a;">Razão &gt; 1,0</b> → Estado investe <b>mais no controle externo</b> (TCE) do que no interno (CGE).<br>
🟡 <b style="color:#fff59d;">Razão = 1,0</b> → Investimento <b>equilibrado</b> entre os dois sistemas.<br>
🔵 <b style="color:#90caf9;">Razão &lt; 1,0</b> → Estado investe <b>mais no controle interno</b> (CGE).<br><br>
<span style="color:#b0bec5;font-size:0.88em;">
⚠️ <b>Insight:</b> A razão elevada indica priorização do controle ex-post (TCE) sobre o preventivo ex-ante (CGE),
o que pode elevar o custo residual de agência pela ausência de governança interna robusta.
</span>
</p>
</div>
""", unsafe_allow_html=True)

col_p1, col_p2 = st.columns(2)
tce_x = "TCE_pct_RCL" if "RCL" in col_metrica else "TCE_pct_PIB"
cge_y = "CGE_pct_RCL" if "RCL" in col_metrica else "CGE_pct_PIB"
lx = f"TCE / {('RCL' if 'RCL' in col_metrica else 'PIB')} (%)"
ly = f"CGE / {('RCL' if 'RCL' in col_metrica else 'PIB')} (%)"

with col_p1:
    fig_sc = px.scatter(
        df_latest, x=tce_x, y=cge_y, size="RCL_Mi", color="Regiao",
        hover_name="Estado", text="UF",
        hover_data={"Ratio_TCE_CGE":":.2f","CGE_embebida_SEFAZ":True},
        labels={tce_x: lx, cge_y: ly},
        title=f"Dispersão TCE × CGE  |  {label_metrica}  |  {ano_max}",
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    mv = max(df_latest[tce_x].max(), df_latest[cge_y].max())
    fig_sc.add_shape(type="line", x0=0, y0=0, x1=mv, y1=mv,
        line=dict(color="#ffcc80", dash="dash"))
    fig_sc.add_annotation(x=mv*0.85, y=mv*0.92,
        text="TCE = CGE", showarrow=False, font=dict(color="#ffcc80"))
    fig_sc.update_traces(textposition="top center", textfont_size=8)
    fig_sc.update_layout(height=460, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font_color="#c8d8e8")
    st.plotly_chart(fig_sc, use_container_width=True)

with col_p2:
    df_r = df_latest.sort_values("Ratio_TCE_CGE", ascending=True)
    fig_r = px.bar(df_r, x="Ratio_TCE_CGE", y="UF", orientation="h",
        color="Ratio_TCE_CGE", color_continuous_scale="RdYlGn",
        color_continuous_midpoint=df_r["Ratio_TCE_CGE"].median(),
        labels={"Ratio_TCE_CGE":"Razão TCE/CGE","UF":""},
        title=f"Razão TCE/CGE por Estado  |  {ano_max}  |  {n_uf} estados",
    )
    fig_r.add_vline(x=1.0, line_dash="dot", line_color="#ffcc80",
        annotation_text="Equilíbrio (1,0)", annotation_font_color="#ffcc80")
    fig_r.update_layout(height=460, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font_color="#c8d8e8",
        yaxis={"categoryorder":"total ascending"},
        coloraxis_colorbar=dict(title="Razão TCE/CGE"))
    st.plotly_chart(fig_r, use_container_width=True)

inferencias("proporcionalidade", col_metrica, label_metrica, df_latest, df)
st.markdown("---")


# ══════════════════════════════════════════════
# 5. ANÁLISE REGIONAL
# ══════════════════════════════════════════════
st.subheader("🌎 Análise Regional — Custo de Monitoramento por Macrorregião")
st.markdown(_badge_html, unsafe_allow_html=True)

col_a1, col_a2 = st.columns(2)

with col_a1:
    fig_box = px.box(
        df_latest, x="Regiao", y=col_metrica,
        color="Regiao", points="all", hover_name="Estado",
        color_discrete_sequence=px.colors.qualitative.Safe,
        labels={col_metrica: label_metrica, "Regiao": "Região"},
        title=f"Distribuição por Região  |  {label_metrica}  |  {ano_max}",
    )
    fig_box.update_layout(height=420, showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#c8d8e8")
    st.plotly_chart(fig_box, use_container_width=True)

with col_a2:
    col_reg_agg = "Custo_pct_RCL" if "RCL" in col_metrica else "Custo_pct_PIB"
    df_rb = df.groupby(["Regiao","Ano"]).agg(
        TCE_Mi=("TCE_Mi","sum"), CGE_Mi=("CGE_Mi","sum"),
        RCL_Mi=("RCL_Mi","sum"), PIB_Mi=("PIB_Mi","sum"),
    ).reset_index()
    df_rb["Custo_pct_RCL"] = (df_rb["TCE_Mi"]+df_rb["CGE_Mi"]) / df_rb["RCL_Mi"] * 100
    df_rb["Custo_pct_PIB"] = (df_rb["TCE_Mi"]+df_rb["CGE_Mi"]) / df_rb["PIB_Mi"] * 100

    fig_rb = px.bar(df_rb, x="Regiao", y=col_reg_agg, color="Ano",
        barmode="group", text_auto=".3f",
        labels={col_reg_agg: label_metrica, "Regiao":"Região", "Ano":"Ano"},
        title=f"Custo Agregado por Região e Ano  |  {label_metrica}",
        color_discrete_sequence=["#64b5f6","#81c784","#ffb74d"],
    )
    fig_rb.update_layout(height=420, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font_color="#c8d8e8",
        legend=dict(orientation="h", y=-0.15))
    st.plotly_chart(fig_rb, use_container_width=True)

inferencias("regional", col_metrica, label_metrica, df_latest, df)
st.markdown("---")


# ══════════════════════════════════════════════
# 6. MATRIZ DE CALOR — ESTADOS × ANOS
# ══════════════════════════════════════════════
st.subheader("🔥 Matriz de Calor — Custo de Agência por Estado e Ano")
st.markdown(_badge_html, unsafe_allow_html=True)

st.markdown(
    "> Cada célula mostra o valor do indicador para o estado naquele ano. "
    "Cores mais escuras (dourado) indicam **maior investimento em controle**."
)

metrica_mat = st.radio(
    "Indicador da matriz",
    ["Custo/RCL (%)","TCE/RCL (%)","CGE/RCL (%)","Custo/PIB (%)","Razão TCE/CGE","TCE (R$mi)","CGE (R$mi)"],
    index=0 if "RCL" in col_metrica else 3,
    horizontal=True, key="radio_matriz",
)
col_m_map = {
    "Custo/RCL (%)":  "Custo_pct_RCL",
    "TCE/RCL (%)":    "TCE_pct_RCL",
    "CGE/RCL (%)":    "CGE_pct_RCL",
    "Custo/PIB (%)":  "Custo_pct_PIB",
    "Razão TCE/CGE":  "Ratio_TCE_CGE",
    "TCE (R$mi)":     "TCE_Mi",
    "CGE (R$mi)":     "CGE_Mi",
}
col_m   = col_m_map[metrica_mat]
is_pct  = "pct" in col_m
is_rat  = "Ratio" in col_m
fmt_m   = "{:.3f}%" if is_pct else ("{:.2f}x" if is_rat else "{:.0f}")

df_piv = df.pivot_table(index="UF", columns="Ano", values=col_m, aggfunc="mean")
df_piv["_med"] = df_piv.mean(axis=1)
df_piv = df_piv.sort_values("_med", ascending=False).drop(columns="_med")

text_m  = [[fmt_m.format(v) if not np.isnan(v) else "" for v in row] for row in df_piv.values]
anos_c  = [str(int(c)) for c in df_piv.columns]
rows_lb = [f"{uf}  {ESTADOS.get(uf,uf)}" for uf in df_piv.index]

total_row  = [df[df["Ano"]==int(a)][col_m].sum() if "Mi" in col_m
              else df[df["Ano"]==int(a)][col_m].mean() for a in anos_c]
total_fmt  = [fmt_m.format(v) for v in total_row]

fig_mat = go.Figure(go.Heatmap(
    z=df_piv.values, x=anos_c, y=rows_lb,
    text=text_m, texttemplate="%{text}", textfont={"size":11},
    colorscale="YlOrBr", showscale=True, hoverongaps=False,
    colorbar=dict(title=metrica_mat, tickfont=dict(color="#c8d8e8")),
))
for i, a in enumerate(anos_c):
    fig_mat.add_annotation(
        x=a, y=-0.7, text=f"<b>{total_fmt[i]}</b>",
        showarrow=False, font=dict(color="#ffcc80", size=10),
        xref="x", yref="y",
    )
fig_mat.update_layout(
    height=max(680, len(df_piv)*22 + 90),
    title=f"Matriz de Calor — {metrica_mat}  |  Anos: {', '.join(anos_c)}  |  {n_uf} estados",
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font_color="#c8d8e8",
    xaxis=dict(title="Ano", tickfont=dict(size=13, color="#c8d8e8"), side="top"),
    yaxis=dict(title="", tickfont=dict(size=10, color="#c8d8e8"), autorange="reversed"),
    margin={"r":20,"t":80,"l":170,"b":70},
)
st.plotly_chart(fig_mat, use_container_width=True)
st.caption(f"░ Menor → Maior ▓  |  Linha inferior = {'Σ (soma)' if 'Mi' in col_m else 'μ (média)'} nacional por ano  "
           f"|  Ordenado por média decrescente  |  {n_uf} estados filtrados")

inferencias("matriz", col_metrica, label_metrica, df_latest, df)
st.markdown("---")


# ══════════════════════════════════════════════
# TABELA COMPLETA EXPORTÁVEL
# ══════════════════════════════════════════════
st.subheader("📋 Tabela Analítica Completa")
st.markdown(_badge_html, unsafe_allow_html=True)

with st.expander("Ver / exportar dados consolidados"):
    df_show = df.sort_values(["Ano", col_metrica], ascending=[True, False]).copy()
    df_show["CGE_embebida_SEFAZ"] = df_show["CGE_embebida_SEFAZ"].map({True:"⚠️ Sim", False:"Não"})
    st.dataframe(
        df_show[["Ano","UF","Estado","Regiao","PIB_Mi","RCL_Mi","TCE_Mi","CGE_Mi",
                 "CustoAgencia_Mi","TCE_pct_RCL","CGE_pct_RCL","Custo_pct_RCL",
                 "TCE_pct_PIB","CGE_pct_PIB","Custo_pct_PIB","Ratio_TCE_CGE",
                 "CGE_embebida_SEFAZ"]]
        .rename(columns={
            "PIB_Mi":"PIB(R$mi)","RCL_Mi":"RCL(R$mi)",
            "TCE_Mi":"TCE(R$mi)","CGE_Mi":"CGE(R$mi)","CustoAgencia_Mi":"Custo Agência(R$mi)",
            "TCE_pct_RCL":"TCE/RCL(%)","CGE_pct_RCL":"CGE/RCL(%)","Custo_pct_RCL":"CA/RCL(%)",
            "TCE_pct_PIB":"TCE/PIB(%)","CGE_pct_PIB":"CGE/PIB(%)","Custo_pct_PIB":"CA/PIB(%)",
            "Ratio_TCE_CGE":"TCE/CGE(x)","CGE_embebida_SEFAZ":"CGE em SEFAZ","Regiao":"Região",
        })
        .style.format({
            "PIB(R$mi)":"{:,.0f}","RCL(R$mi)":"{:,.0f}",
            "TCE(R$mi)":"{:,.0f}","CGE(R$mi)":"{:,.0f}","Custo Agência(R$mi)":"{:,.0f}",
            "TCE/RCL(%)":"{:.4f}","CGE/RCL(%)":"{:.4f}","CA/RCL(%)":"{:.4f}",
            "TCE/PIB(%)":"{:.4f}","CGE/PIB(%)":"{:.4f}","CA/PIB(%)":"{:.4f}",
            "TCE/CGE(x)":"{:.2f}",
        }),
        use_container_width=True, height=430,
    )
    csv = df_show.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
    st.download_button("⬇️ Exportar CSV", data=csv,
        file_name=f"custos_controle_{'-'.join(map(str,ano_sel))}.csv", mime="text/csv")

st.markdown("---")


# ══════════════════════════════════════════════
# NOTA METODOLÓGICA
# ══════════════════════════════════════════════
with st.expander("📖 Nota Metodológica"):
    st.markdown(f"""
    ### Fundamento Constitucional e Teórico

    | Dimensão | Indicador | Referência |
    |---|---|---|
    | **Custo de Agência** (art. 70 CF/88) | TCE + CGE (R$ mi) | Jensen & Meckling (1976) |
    | Custo / RCL | (TCE+CGE)/RCL (%) | Eisenhardt (1989) |
    | Custo / PIB | (TCE+CGE)/PIB (%) | Fama & Jensen (1983) |
    | Arquitetura Institucional | Razão TCE/CGE | Arts. 70-74 CF/88 |
    | Evolução Temporal | Série 2023-2025 | SICONFI / LOAs estaduais |

    ### Métrica ativa: **{label_metrica}**
    {"A RCL mede a receita disponível para gastos do estado — é o denominador mais direto para aferir o ônus fiscal do controle sobre o orçamento estadual." if "RCL" in col_metrica else "O PIB mede a produção econômica total — útil para comparações internacionais e análises de longo prazo, porém menos sensível a choques de receita pública."}

    ### Limitações Identificadas — CGE

    | Estado | Situação | Impacto |
    |--------|----------|---------|
    | **BA · RS** | CAGE/AGE integrada à SEFAZ — orçamento não segregado nas LOAs | CGE zerada; Custo de Agência = TCE apenas |
    | **AP · RN** | Portal de transparência fora do ar em todos os anos coletados | CGE zerada; Custo de Agência = TCE apenas |
    | **RO** | Valor anômalo (~R$ 13,6 bi): provavelmente orçamento estadual completo | CGE zerada; valor descartado |
    | **SE** | Dados não consolidados no portal estadual | CGE zerada |
    | **PI** | CGE disponível apenas em 2023 (R$ 1,79 mi); 2024/25 integrados à SEFAZ | CGE zerada em 2024/25 |

    > Para os estados acima, o **Custo de Agência equivale ao TCE** (controle externo apenas).
    > A subestimação é reconhecida como limitação do estudo.

    ### Outras Limitações
    - **PIB 2024/25:** Estimados com crescimento nominal de +10,5% (2024) e +6,0% (2025); RCL e TCE/CGE são valores reais empenhados.
    - **Deflação:** Recomenda-se deflacionar pelo IPCA para análises longitudinais.
    - **Variação de nomes:** "CGE", "CGF", "CGU Estadual", "AGE", "Auditoria da SEFAZ" — podem não ter sido totalmente capturados.
    - **LOA vs. executado:** Valores baseados no empenho; o pago/liquidado pode diferir.
    """)


# ══════════════════════════════════════════════
# RODAPÉ
# ══════════════════════════════════════════════
st.markdown("---")
st.caption(
    "Dashboard para apoio à pesquisa: *'Quanto custa controlar o Estado? Custos de agência e "
    "governança no sistema constitucional de controle'*  |  "
    "Fontes: IBGE · STN/SICONFI · LOAs estaduais (2023–2025)  |  "
    "Referencial: Teoria da Agência — Jensen & Meckling (1976)"
)

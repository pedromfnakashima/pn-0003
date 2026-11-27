"""Municípios de MS: evolução das disponibilidades de caixa da Prefeitura, do RPPS e da Câmara Municipal (Siconfi)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from ms_fiscal import caixa_poderes as CP
from ms_fiscal import graficos as G
from ms_fiscal import ui
from paginas.poderes_caixa import _br, _layout, _rgba, freq

PO = CP.PO_MUNICIPIO
COR_PO = {"Prefeitura (Executivo)": G.CORES[0], "RPPS municipal": G.CORES[3], "Câmara Municipal": G.CORES[1],
          "Outros códigos": G.OUTROS}
PODER_RGF = {"E": "Executivo (Prefeitura)", "L": "Legislativo (Câmara)"}
MESES = G.MESES


@st.cache_data(show_spinner=False)
def _dados(assin: str) -> dict:
    d = CP.carregar()
    if not d or "municipios_caixa" not in d:
        return {}
    mc = d["municipios_caixa"].copy()
    mc["orgao"] = mc["poder_orgao"].map(PO).fillna("Outros códigos")
    mc["data"] = pd.to_datetime(dict(year=mc["ano"], month=mc["mes"], day=1))
    nomes = d["municipios"].set_index("cod_ibge")["ente"]
    mc["municipio"] = mc["cod_ibge"].map(nomes)
    rgf = CP.rgf_municipios(d["municipios_rgf"])
    rgf["municipio"] = rgf["cod_ibge"].map(nomes)
    return {"mc": mc, "rgf": rgf, "mun": d["municipios"], "geo": d["geo"], "meta": d["meta"]}


def render() -> None:
    st.title("Municípios de MS: disponibilidades de caixa")
    st.caption("Saldo em conta (caixa e equivalentes de caixa) da Prefeitura, do regime próprio de previdência (RPPS) e "
               "da Câmara Municipal dos 79 municípios de Mato Grosso do Sul, mês a mês desde 2019 (MSC), e caixa bruta e "
               "líquida em 31/12 publicada no RGF Anexo 5.")
    d = _dados(ui.assinatura_caixa_poderes())
    if not d:
        ui.sem_dados("disponibilidades dos municípios", "python coletar.py --caixa-poderes")
        return
    mc, rgf, mun = d["mc"], d["rgf"], d["mun"]
    ult = mc["data"].max()
    n_ult = mc.loc[mc["data"] == ult, "cod_ibge"].nunique()
    st.info(f"**Dados até:** MSC de {MESES[ult.month - 1]}/{ult.year} ({n_ult} de 79 municípios já entregaram esse mês) "
            f"e RGF Anexo 5 de {int(rgf['exercicio'].max())}. Valores correntes em R\\$.", icon="🗓️")
    with st.expander("ℹ️ De onde vêm os dados e como foram tratados", expanded=False):
        st.markdown("""
- **Fonte:** API de dados abertos do Siconfi (Tesouro Nacional), baixada pelos scripts `siconfi_download.py` /
  `siconfi_atualizar.py` (repositório ppn_0001) e extraída para o painel por `python coletar.py --caixa-poderes`.
- **Saldo mensal:** endpoint `/msc_patrimonial`, matriz agregada (MSCC), classe 1, saldo final (`ending_balance`),
  contas que começam por **1.1.1** (caixa e equivalentes de caixa); saldo = débitos − créditos. Separação pelo código
  de **Poder/órgão** da MSC: **10131** Prefeitura (Poder Executivo municipal: administração direta e indireta),
  **10132** RPPS municipal (fundo ou instituto de previdência) e **20231** Câmara Municipal. Outros códigos lançados
  por engano por alguns municípios aparecem como "Outros códigos".
- **Aplicações do RPPS:** os recursos de previdência ficam, em geral, em investimentos (conta 1.1.4 e grupo 1.2), que
  **não** são caixa e equivalentes; por isso o caixa do RPPS costuma ser pequeno.
- **Caixa bruta e líquida em 31/12:** endpoint `/rgf`, Anexo 5, do último período do ano (3º quadrimestre ou, para
  municípios com menos de 50 mil habitantes que optaram pela divulgação semestral, 2º semestre – LRF, art. 63). Linha
  de total do demonstrativo; caixa líquida = caixa líquida antes dos restos a pagar não processados − esses restos
  a pagar (Manual de Demonstrativos Fiscais). Prefeitura = `co_poder` E (inclui RPPS); Câmara = `co_poder` L.
- **Cobertura:** nem toda Câmara publica o RGF no Siconfi com o Anexo 5; meses sem MSC entregue ficam vazios
  (nunca são preenchidos com zero).
- **Mapa:** malha municipal do IBGE (API de malhas v3, qualidade mínima).
""")
    abas = st.tabs(["📈 Evolução mensal", "🗺️ Mapa e ranking", "⚖️ Bruta e líquida (RGF)", "📋 Tabela completa"])
    with abas[0]:
        _evolucao(mc, mun)
    with abas[1]:
        _mapa(mc, d["geo"], ult)
    with abas[2]:
        _rgf(rgf, mun)
    with abas[3]:
        _tabela(mc, ult)


def _escolher_municipios(mun, chave, padrao=("Campo Grande", "Dourados", "Três Lagoas")):
    nomes = sorted(mun["ente"].tolist())
    return st.multiselect("Municípios (até 8)", nomes, default=[n for n in padrao if n in nomes], max_selections=8,
                          key=chave, placeholder="Escolha um ou mais municípios")


def _evolucao(mc, mun):
    st.markdown("### Evolução do saldo em conta (conta 1.1.1) – mensal")
    freq("Frequência: mensal (saldo no fim de cada mês, desde jan/2019)")
    c1, c2, c3 = st.columns([3, 2, 2])
    with c1:
        sel = _escolher_municipios(mun, "mc_sel")
    orgs = c2.multiselect("Poder/órgão", list(PO.values()) + ["Outros códigos"],
                          default=["Prefeitura (Executivo)", "RPPS municipal", "Câmara Municipal"], key="mc_org")
    modo = c3.radio("Exibição", ["Um painel por município", "Municípios no mesmo eixo (soma dos órgãos)"], key="mc_modo")
    if not sel:
        st.info("Escolha ao menos um município.")
        return
    x = mc[mc["municipio"].isin(sel) & mc["orgao"].isin(orgs or list(PO.values()))]
    x = ui.ajustar(x, ["saldo"])
    if modo.startswith("Um painel"):
        from plotly.subplots import make_subplots
        fig = make_subplots(rows=len(sel), cols=1, shared_xaxes=True, vertical_spacing=0.05, subplot_titles=sel)
        for i, m in enumerate(sel, 1):
            for o in orgs:
                s = x[(x["municipio"] == m) & (x["orgao"] == o)].sort_values("data")
                if s.empty:
                    continue
                fig.add_scatter(x=s["data"], y=s["saldo"] / 1e6, mode="lines", name=o, legendgroup=o, showlegend=i == 1,
                                line=dict(color=COR_PO[o], width=2), row=i, col=1,
                                hovertemplate=f"{m} – {o}<br>%{{x|%m/%Y}}: R$ %{{y:,.2f}} mi<extra></extra>")
                fig.add_annotation(x=s["data"].iloc[-1], y=s["saldo"].iloc[-1] / 1e6, text=_br(s["saldo"].iloc[-1] / 1e6),
                                   showarrow=False, xanchor="left", xshift=5, font=dict(size=10, color=COR_PO[o]), row=i, col=1)
            fig.update_yaxes(title_text="R$ mi", rangemode="tozero", row=i, col=1)
        fig = _layout(fig, 250 * len(sel) + 80, eixo="R$ mi", legenda_baixo=True)
        fig.update_layout(hovermode="x unified")
    else:
        s = x.groupby(["municipio", "data"], as_index=False)["saldo"].sum()
        fig = go.Figure()
        for i, m in enumerate(sel):
            t = s[s["municipio"] == m]
            fig.add_scatter(x=t["data"], y=t["saldo"] / 1e6, mode="lines", name=m, line=dict(width=2, color=G.CORES[i % 8]),
                            hovertemplate=f"{m}: R$ %{{y:,.2f}} mi<extra></extra>")
        fig = _layout(fig, 500, eixo="R$ milhões")
        fig.update_layout(hovermode="x unified")
    fig.update_xaxes(hoverformat="%m/%Y")
    ui.grafico(fig, "mc_g1", "siconfi_msc_municipios", nota="conta 1.1.1, saldo final do mês, por Poder/órgão (R\\$ milhões)")

    st.markdown("### Posição em 31/12 de cada ano, por Poder/órgão – anual")
    freq("Frequência: anual (posição em 31/12) e o último mês entregue")
    m = st.selectbox("Município", sorted(mun["ente"]), index=sorted(mun["ente"]).index(sel[0]), key="mc_m1")
    t = mc[(mc["municipio"] == m)]
    ultm = t["data"].max()
    t = t[(t["mes"] == 12) | (t["data"] == ultm)]
    t = t.assign(quando=np.where(t["mes"] == 12, t["ano"].astype(str), f"{MESES[ultm.month - 1]}/{ultm.year}"))
    p = t.pivot_table(index="quando", columns="orgao", values="saldo", aggfunc="sum").fillna(0) / 1e6
    p = p.reindex(sorted(p.index, key=lambda q: (len(q) > 4, q)))
    fig = go.Figure()
    for o in [c for c in COR_PO if c in p.columns]:
        fig.add_bar(x=p.index, y=p[o], name=o, marker_color=COR_PO[o], text=[_br(v) for v in p[o]], textposition="outside",
                    textangle=-90 if len(p.columns) > 2 else 0, cliponaxis=False, textfont=dict(size=10),
                    hovertemplate=f"{o}<br>%{{x}}: R$ %{{y:,.2f}} mi<extra></extra>")
    fig = _layout(fig, 440, f"{m}: saldo em conta por Poder/órgão")
    fig.update_layout(barmode="group", bargap=0.2)
    fig.update_yaxes(range=[min(0, p.values.min() * 1.3), p.values.max() * 1.3])
    ui.grafico(fig, "mc_g2", "siconfi_msc_municipios", nota="R\\$ milhões", valores=False)


def _mapa(mc, geo, ult):
    st.markdown("### Mapa e ranking do saldo em conta")
    c1, c2 = st.columns([2, 2])
    datas = sorted(mc["data"].unique(), reverse=True)
    cobertura = mc.groupby("data")["cod_ibge"].nunique()
    completo = cobertura[cobertura == cobertura.max()].index.max()      # mês mais recente com todos os municípios
    ref = c1.selectbox("Mês", datas, index=datas.index(completo), key="mc_mapa_mes",
                       format_func=lambda d: f"{pd.Timestamp(d).strftime('%m/%Y')} ({cobertura[d]} municípios)",
                       help="Fim do mês da MSC. No mês mais recente, alguns municípios podem ainda não ter entregado.")
    org = c2.selectbox("Poder/órgão", ["Todos (soma)", *PO.values()], key="mc_mapa_org")
    freq(f"Frequência: mensal (posição no fim de {pd.Timestamp(ref).strftime('%m/%Y')})")
    x = mc[mc["data"] == ref]
    if org != "Todos (soma)":
        x = x[x["orgao"] == org]
    s = x.groupby(["cod_ibge", "municipio"], as_index=False)["saldo"].sum()
    s["R$ milhões"] = s["saldo"] / 1e6
    if geo:
        fig = px.choropleth(s, geojson=geo, locations="cod_ibge", color="R$ milhões", hover_name="municipio",
                            color_continuous_scale=G.SEQ, projection="mercator")
        fig.update_geos(fitbounds="locations", visible=False)
        fig.update_traces(hovertemplate="%{hovertext}<br>R$ %{z:,.2f} mi<extra></extra>", marker_line_color="white",
                          marker_line_width=0.6)
        fig.update_layout(height=560, margin=dict(l=0, r=0, t=10, b=0), separators=",.",
                          coloraxis_colorbar=dict(title="R$ mi"))
        st.caption("Município em branco = sem MSC entregue ao Siconfi nesse mês. Passe o cursor para ver o valor.")
        ui.grafico(fig, "mc_mapa", "siconfi_msc_municipios", "ibge_malhas",
                   nota=f"{org}; escala contínua de cor (R\\$ milhões)",
                   valores=False)
    st.markdown("**Ranking dos municípios**")
    n = st.slider("Quantos municípios mostrar", 10, 79, 20, key="mc_rank_n")
    r = s.sort_values("R$ milhões", ascending=False).head(n)
    fig = go.Figure(go.Bar(x=r["R$ milhões"], y=r["municipio"], orientation="h", marker_color=G.CORES[0],
                           text=[_br(v) for v in r["R$ milhões"]], textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}: R$ %{x:,.2f} mi<extra></extra>"))
    fig = _layout(fig, 26 * len(r) + 90, eixo="")
    fig.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)")
    fig.update_xaxes(title_text="R$ milhões", range=[0, r["R$ milhões"].max() * 1.15])
    ui.grafico(fig, "mc_rank", "siconfi_msc_municipios", nota=f"{org}; R\\$ milhões", valores=False)


def _rgf(rgf, mun):
    st.markdown("### Caixa bruta e líquida em 31/12 (RGF Anexo 5)")
    freq("Frequência: anual (posição em 31/12; 3º quadrimestre ou 2º semestre)")
    c1, c2, c3 = st.columns([3, 2, 2])
    with c1:
        sel = _escolher_municipios(mun, "mr_sel", ("Campo Grande",))
    poder = c2.radio("Poder", list(PODER_RGF), format_func=PODER_RGF.get, key="mr_poder", horizontal=True)
    grupo = c3.radio("Recursos", ["total", "nao_vinculados", "vinculados"], key="mr_grupo",
                     format_func={"total": "Total", "nao_vinculados": "Não vinculados (I)", "vinculados": "Vinculados"}.get)
    if not sel:
        st.info("Escolha ao menos um município.")
        return
    from plotly.subplots import make_subplots
    fig = make_subplots(rows=len(sel), cols=1, vertical_spacing=0.08, subplot_titles=sel)
    for i, m in enumerate(sel, 1):
        t = rgf[(rgf["municipio"] == m) & (rgf["co_poder"] == poder) & (rgf["grupo"] == grupo)].sort_values("exercicio")
        if t.empty:
            fig.add_annotation(text="sem Anexo 5 no Siconfi", x=0.5, y=0.5, xref=f"x{i if i > 1 else ''} domain",
                               yref=f"y{i if i > 1 else ''} domain", showarrow=False, font=dict(color="#5b616b"))
            continue
        anos = t["exercicio"].astype(str)
        for col, nome, op in [("bruta", "Caixa bruta", 0.4), ("liquida", "Caixa líquida (após restos a pagar)", 1)]:
            v = t[col] / 1e6
            fig.add_bar(x=anos, y=v, name=nome, marker_color=_rgba(G.CORES[0], op), showlegend=i == 1, legendgroup=nome,
                        text=[_br(a) for a in v], textposition="outside", textangle=-90, cliponaxis=False,
                        textfont=dict(size=10), row=i, col=1, hovertemplate=f"{m} – {nome}<br>%{{x}}: R$ %{{y:,.2f}} mi<extra></extra>")
        v = pd.concat([t["bruta"], t["liquida"]]) / 1e6
        lo, hi = min(v.min(), 0), max(v.max(), 0)
        pad = (hi - lo) * 0.3 or 1
        fig.update_yaxes(range=[lo - (pad if lo < 0 else 0), hi + pad], title_text="R$ mi", row=i, col=1)
    fig = _layout(fig, 300 * len(sel) + 80, eixo="R$ mi", legenda_baixo=True)
    fig.update_layout(barmode="group", bargap=0.2)
    ui.grafico(fig, "mr_g", "siconfi_rgf_municipios", nota="Anexo 5, linha de total do grupo escolhido (R\\$ milhões)",
               valores=False)
    st.caption("Barra clara = caixa bruta; barra escura = caixa líquida após os restos a pagar e demais obrigações "
               "financeiras. Abaixo de zero = insuficiência de caixa.")

    st.markdown("**Municípios com caixa líquida negativa (insuficiência de caixa) no total do Anexo 5**")
    freq("Frequência: anual (posição em 31/12)")
    neg = rgf[(rgf["grupo"] == "total") & (rgf["liquida"] < 0)].copy()
    neg = pd.DataFrame({"Ano": neg["exercicio"].astype(str), "Município": neg["municipio"],
                        "Poder": neg["co_poder"].map(PODER_RGF), "Caixa bruta (R$ mi)": neg["bruta"] / 1e6,
                        "Caixa líquida (R$ mi)": neg["liquida"] / 1e6})
    ui.tabela(neg, "mr_neg", moeda=["Caixa bruta (R$ mi)", "Caixa líquida (R$ mi)"], ordenar_padrao="(ordem original)",
              fontes=("siconfi_rgf_municipios",))


def _tabela(mc, ult):
    st.markdown("### Saldo em conta em 31/12 de cada ano e no último mês, por município e Poder/órgão (R\\$ milhões)")
    freq("Frequência: anual (31/12) e mensal (última coluna)")
    org = st.selectbox("Poder/órgão", ["Todos (soma)", *PO.values()], key="mt_org")
    x = mc if org == "Todos (soma)" else mc[mc["orgao"] == org]
    x = x[(x["mes"] == 12) | (x["data"] == ult)]
    x = x.assign(col=np.where(x["mes"] == 12, x["ano"].astype(str), f"{MESES[ult.month - 1]}/{ult.year}"))
    p = x.pivot_table(index="municipio", columns="col", values="saldo", aggfunc="sum") / 1e6
    p = p.reindex(columns=sorted(p.columns, key=lambda q: (len(q) > 4, q))).reset_index().rename(columns={"municipio": "Município"})
    ui.tabela(p, "mt_tab", moeda=[c for c in p.columns if c != "Município"], fontes=("siconfi_msc_municipios",),
              nota=org, ordenar_padrao="(ordem original)")

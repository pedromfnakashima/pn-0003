"""Poderes de MS: saldos em conta e devoluções de duodécimos (Siconfi: MSC e RGF Anexo 5).

Reproduz, com gráficos interativos, os gráficos e tabelas da apresentação "Devoluções de duodécimos e saldos em conta
dos Poderes de MS" (notebook ppn_0001/notebooks/devolucoes-saldos-poderes-ms.ipynb). Só contas e linhas oficiais.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from ms_fiscal import caixa_poderes as CP
from ms_fiscal import graficos as G
from ms_fiscal import ui
from ms_fiscal.textos_poderes import TEXTOS

ORDEM = CP.ORDEM
NOMES = CP.NOMES
COR = {"ALEMS": G.CORES[0], "TCE": G.CORES[2], "TJ": G.CORES[7], "MP": G.CORES[3], "DPE": G.CORES[6],
       "EXEC": "#495057", "RPPS": G.OUTROS}
MESES = G.MESES
FONTE_MSC = ("siconfi_msc_poderes",)
FONTE_RGF = ("siconfi_rgf_a5_poderes",)
MI = 1e6


# ------------------------------------------------------------------ utilidades
def _br(v: float, casas: int = 1) -> str:
    if v is None or pd.isna(v):
        return "–"
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def explicar(chave: str, aberto: bool = False, titulo: str = "📖 Como ler e conferir") -> None:
    """Explicação didática (da apresentação): o que é, de onde vêm os dados, o que mostra, como conferir."""
    t = TEXTOS.get(chave)
    if not t:
        return
    with st.expander(titulo, expanded=aberto):
        for cab, txt in t["secoes"]:
            txt, cab = txt.replace("$", "\\$"), cab.replace("$", "\\$")
            corpo = "\n".join(("- " + l[1:].strip()) if l.startswith("•") else l for l in txt.split("\n"))
            if cab.startswith("O que mostra"):
                cab += " (leitura de 27/11/2026: MSC até out/2026, RGF até 2025)"
            st.markdown(f"**{cab}**\n\n{corpo}")


def freq(txt: str) -> None:
    st.caption(f"🕒 **{txt}**")


def _layout(fig: go.Figure, altura: int = 420, titulo: str | None = None, eixo: str = "R$ milhões",
            legenda_baixo: bool = False) -> go.Figure:
    """Layout comum. Gráficos com subtítulos por painel (make_subplots) levam a legenda para baixo."""
    leg = (dict(orientation="h", yanchor="top", y=-55 / altura, xanchor="left", x=0, title_text="") if legenda_baixo
           else dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title_text=""))
    fig.update_layout(height=altura, margin=dict(l=8, r=8, t=(80 if titulo else 40), b=(80 if legenda_baixo else 8)),
                      separators=",.", title=dict(text=titulo or "", x=0, xanchor="left", font=dict(size=15)),
                      legend=leg,
                      font=dict(family="Inter, system-ui, sans-serif", size=12), hoverlabel=dict(namelength=-1))
    fig.update_xaxes(showgrid=False)
    for tr in fig.data:  # anos e meses como texto: eixo de categorias (senão o Plotly lê "2022" como número)
        xs = tr.x if tr.x is not None else ()
        if tr.type == "bar" and len(xs) and isinstance(xs[0], str):
            fig.update_xaxes(type="category", selector=dict(anchor=tr.yaxis))
    fig.update_yaxes(gridcolor="rgba(128,128,128,0.18)", zeroline=True, zerolinecolor="rgba(128,128,128,0.55)",
                     title_text=eixo, title_font_size=11)
    return fig


def _rgba(cor: str, alfa: float) -> str:
    """Cor hexadecimal com transparência só no preenchimento (o rótulo da barra continua opaco e legível)."""
    if not cor.startswith("#") or alfa >= 1:
        return cor
    r, g, b = (int(cor[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r},{g},{b},{alfa})"


def _barras_rotulo(fig, x, y, nome, cor, opac=1.0, casas=1, row=None, col=None, largura=None, ang=None,
                   zero_vazio=False):
    """Barras com o valor escrito fora de cada barra; `zero_vazio` omite o rótulo das barras nulas."""
    txt = [("" if pd.isna(v) or (zero_vazio and abs(v) < 0.05) else _br(v, casas)) for v in y]
    kw = dict(row=row, col=col) if row else {}
    fig.add_bar(x=x, y=y, name=nome, marker_color=_rgba(cor, opac), text=txt, textposition="outside",
                textangle=0 if ang is None else ang, cliponaxis=False, width=largura,
                textfont=dict(size=11, color="#3d4148"), constraintext="none",
                hovertemplate=f"{nome}<br>%{{x}}: R$ %{{y:,.2f}}<extra></extra>", **kw)


def _folga(fig, vals, fator=0.14):
    """Folga no eixo y para os rótulos fora da barra (maior quando o rótulo está girado)."""
    v = pd.Series(np.asarray(vals, dtype=float)).dropna()
    if v.empty:
        return
    lo, hi = min(v.min(), 0), max(v.max(), 0)
    pad = (hi - lo) * fator or 1
    fig.update_yaxes(range=[lo - (pad if lo < 0 else 0), hi + pad])


@st.cache_data(show_spinner=False)
def _dados(assin: str) -> dict:
    d = CP.carregar()
    if not d:
        return {}
    d["rgf_bl"] = CP.bruta_liquida(d["rgf_estado"])
    d["anual"] = CP.movimentos_anuais(d["movimentos"])
    d["dev_mes"] = CP.devolucoes_mensais(d["movimentos"])
    cm = d["caixa_mensal"].copy()
    cm["data"] = pd.to_datetime(dict(year=cm["ano"], month=cm["mes"], day=1))
    d["caixa_mensal"] = cm
    return d


# ------------------------------------------------------------------ página
def render() -> None:
    st.title("Poderes de MS: saldos em conta e devoluções de duodécimos")
    st.caption("Assembleia Legislativa (ALEMS), Tribunal de Contas (TCE), Tribunal de Justiça (TJ), Ministério Público "
               "(MP), Defensoria Pública (DPE) e Poder Executivo. Fonte: Siconfi/STN, Matriz de Saldos Contábeis (MSC) "
               "e RGF Anexo 5. Só contas e linhas oficiais (PCASP, MCASP e Manual de Demonstrativos Fiscais).")
    d = _dados(ui.assinatura_caixa_poderes())
    if not d:
        ui.sem_dados("saldos e devoluções dos Poderes", "python coletar.py --caixa-poderes")
        return
    ult = d["meta"]["ultimo_mes_msc"]
    ua, um = int(ult[:4]), int(ult[5:])
    st.session_state["_cp_ult"] = (ua, um)
    ui.base_legal(
        mcasp=[], lrf=["art42"],
        extra=["CF, art. 168: os recursos do orçamento dos Poderes, do MP e da DPE são entregues até o dia 20 de cada "
               "mês (duodécimos); §2º (EC 109/2021): o saldo financeiro no fim do ano é restituído ao caixa único do "
               "Tesouro ou deduzido das primeiras parcelas do ano seguinte.",
               "Nota Técnica SEI 57145/2022/ME (STN): roteiro contábil da restituição do saldo de duodécimos.",
               "PCASP: VPD 3.5.1.1.2.09 e VPA 4.5.1.1.2.09 (devolução de transferências); VPA 4.5.1.1.2.02 (repasse "
               "recebido); conta 1.1.1 (caixa e equivalentes de caixa); DDR 8.2.1.1.1 (disponibilidade por destinação "
               "de recursos = superávit financeiro, MCASP Parte IV, 3.5.3.3).",
               "MDF (STN), RGF Anexo 5: disponibilidade de caixa bruta e líquida por vinculação de recursos (LRF, "
               "art. 55, III, a)."])
    st.info(f"**Dados até:** MSC de {MESES[um - 1]}/{ua} (mensal) e RGF Anexo 5 de "
            f"{int(d['rgf_bl']['exercicio'].max())} (anual, 31/12). Valores em **R\\$ milhões** (Poderes) e **R\\$ bilhões** "
            "(Executivo), correntes.", icon="🗓️")

    abas = st.tabs(["🧭 Resumo", "📦 Entregas", "💰 Saldos em conta", "⚖️ Bruta e líquida", "🧮 Superávit (DDR)",
                    "🏷️ Vinculação", "↩️ Devoluções", "🏛️ Executivo", "🔬 Metodologia"])
    with abas[0]:
        _resumo(d, ua, um)
    with abas[1]:
        _entregas(d)
    with abas[2]:
        _saldos(d, ua, um)
    with abas[3]:
        _bruta_liquida(d)
    with abas[4]:
        _superavit(d)
    with abas[5]:
        _vinculacao(d, ua, um)
    with abas[6]:
        _devolucoes(d, ua, um)
    with abas[7]:
        _executivo(d, ua, um)
    with abas[8]:
        _metodologia(d)


# ------------------------------------------------------------------ abas
def _resumo(d, ua, um):
    cm = d["caixa_mensal"]
    ultimo = cm[(cm["ano"] == ua) & (cm["mes"] == um)]
    dez = cm[(cm["ano"] == ua - 1) & (cm["mes"] == 12)]
    st.markdown(f"#### Saldo em conta (conta 1.1.1 da MSC) em {MESES[um - 1]}/{ua} – mensal")
    cols = [*st.columns(3), *st.columns(3)]
    for col, s in zip(cols, ORDEM):
        v = ultimo.loc[ultimo["sigla"] == s, "saldo"].sum()
        v0 = dez.loc[dez["sigla"] == s, "saldo"].sum()
        ui.metrica(col, s, v, v0, ajuda=f"{NOMES[s]}: caixa e equivalentes de caixa no fim de {MESES[um - 1]}/{ua}. "
                                        f"Variação contra 31/12/{ua - 1}.", vs=f"dez/{ua - 1}")
    tot = ultimo[ultimo["sigla"].isin(ORDEM)]["saldo"].sum()
    ui.metrica(cols[5], "5 Poderes/órgãos", tot, dez[dez["sigla"].isin(ORDEM)]["saldo"].sum(), vs=f"dez/{ua - 1}")
    dv = d["anual"]
    st.markdown("#### Devoluções de duodécimo ao Tesouro (VPD 3.5.1.1.2.09) – anual")
    piv = dv.pivot_table(index="ano", columns="sigla", values="devolucao", aggfunc="sum").reindex(columns=ORDEM).fillna(0) / MI
    piv = piv[piv.index >= 2023]
    cols = st.columns(len(piv) or 1)
    for col, (ano, r) in zip(cols, piv.iterrows()):
        det = " · ".join(f"{s} {_br(v)}" for s, v in r.items() if abs(v) > 0.0005) or "nenhuma"
        col.metric(f"{ano}" + (f" (até {MESES[um - 1]})" if ano == ua else ""), f"R$ {_br(r.sum())} mi", help=det)
        col.caption(det)
    explicar("perguntas", aberto=True, titulo="❓ As duas perguntas e as respostas curtas")
    explicar("conclusoes", titulo="✅ Conclusões")


def _entregas(d):
    st.markdown("### Tabela 1 – O que MS entregou ao Siconfi")
    freq("Frequência: anual (cada linha é um ano; a MSC é mensal e o RGF Anexo 5 sai no 3º quadrimestre)")
    em = d["entregas_msc"]
    m = em[(em["instituicoes"] >= 6) & (em["exercicio"] >= CP.ANO_INICIAL_MSC)]
    t1 = m.groupby("exercicio")["periodo"].agg(["count", "min", "max"]).reset_index()
    t1.columns = ["Ano", "Meses de MSC (6 instituições)", "Primeiro mês", "Último mês"]
    t2 = d["entregas_rgf"].rename(columns={"exercicio": "Ano", "instituicoes": "Instituições com RGF do 3º quadrimestre"})
    t = t2.merge(t1, on="Ano", how="outer").sort_values("Ano")
    t["Ano"] = t["Ano"].astype(str)
    ui.tabela(t, "cp_entregas", ordenar_padrao="(ordem original)", fontes=("siconfi_extrato_poderes",),
              nota="6 instituições = Governo e os cinco Poderes/órgãos")
    explicar("tab1")


def _saldos(d, ua, um):
    cm = d["caixa_mensal"]
    p = cm[cm["sigla"].isin(ORDEM)].pivot_table(index="data", columns="sigla", values="saldo", aggfunc="sum").reindex(
        columns=ORDEM).fillna(0) / MI
    st.markdown("### Gráfico 1 – Saldo em conta mês a mês")
    freq(f"Frequência: mensal (saldo no fim de cada mês, jan/2019 a {MESES[um - 1]}/{ua}); pontos = 31 de dezembro")
    c1, c2 = st.columns([3, 2])
    sel = c1.multiselect("Instituições", ORDEM, default=ORDEM, key="cp_g1_sel", format_func=lambda s: f"{s} – {NOMES[s]}")
    modo = c2.radio("Exibição", ["Um painel por instituição", "Todas no mesmo eixo", "Empilhado (total)"],
                    horizontal=False, key="cp_g1_modo")
    sel = sel or ORDEM
    if ui.valores_reais():
        lg = p.stack().rename("v").reset_index()
        lg["ano"], lg["mes"] = lg["data"].dt.year, lg["data"].dt.month
        lg = ui.ajustar(lg, ["v"])
        p = lg.pivot_table(index="data", columns="sigla", values="v").reindex(columns=ORDEM)
    if modo == "Um painel por instituição":
        fig = make_subplots(rows=len(sel), cols=1, shared_xaxes=True, vertical_spacing=0.04,
                            subplot_titles=[f"{NOMES[s]} ({s})" for s in sel])
        for i, s in enumerate(sel, 1):
            fig.add_scatter(x=p.index, y=p[s], mode="lines", line=dict(color=COR[s], width=2), name=s, row=i, col=1,
                            hovertemplate=f"{s}<br>%{{x|%m/%Y}}: R$ %{{y:,.2f}} mi<extra></extra>", showlegend=False)
            dz = p[s][p.index.month == 12]
            fig.add_scatter(x=dz.index, y=dz.values, mode="markers+text", marker=dict(size=8, color=COR[s],
                            line=dict(color="white", width=1.5)), text=[_br(v) for v in dz], textposition="top center",
                            textfont=dict(size=10), name=f"{s} 31/12", row=i, col=1, showlegend=False,
                            hovertemplate=f"{s} em 31/12/%{{x|%Y}}: R$ %{{y:,.2f}} mi<extra></extra>")
            fig.add_annotation(x=p.index[-1], y=p[s].iloc[-1], text=f"<b>{_br(p[s].iloc[-1])}</b>", showarrow=False,
                               xanchor="left", xshift=6, row=i, col=1, font=dict(size=11))
            fig.update_yaxes(rangemode="tozero", title_text="R$ mi", row=i, col=1)
        fig = _layout(fig, altura=230 * len(sel) + 60, eixo="R$ mi", legenda_baixo=True)
        fig.update_layout(hovermode="x")
    else:
        fig = go.Figure()
        for s in sel:
            if modo == "Empilhado (total)":
                fig.add_scatter(x=p.index, y=p[s], name=s, stackgroup="a", line=dict(width=0.6, color=COR[s]),
                                hovertemplate=f"{s}: R$ %{{y:,.2f}} mi<extra></extra>")
            else:
                fig.add_scatter(x=p.index, y=p[s], name=s, mode="lines", line=dict(width=2, color=COR[s]),
                                hovertemplate=f"{s}: R$ %{{y:,.2f}} mi<extra></extra>")
        if modo == "Empilhado (total)":
            tot = p[sel].sum(axis=1)
            fig.add_scatter(x=tot.index, y=tot, name="Total", mode="lines", line=dict(width=1.5, color="#2b2f36", dash="dot"),
                            hovertemplate="<b>Total: R$ %{y:,.2f} mi</b><extra></extra>")
        fig = _layout(fig, altura=520)
        fig.update_layout(hovermode="x unified")
        fig.update_xaxes(hoverformat="%m/%Y")
    ui.grafico(fig, "cp_g1", *FONTE_MSC, nota="conta 1.1.1, saldo final de cada mês, por Poder/órgão (R\\$ milhões)")
    explicar("graf1")

    st.markdown("### Tabela 2 – Saldo em conta de cada Poder/órgão (R\\$ milhões)")
    freq("Frequência: anual (posição em 31/12) e, na última linha, mensal (último mês entregue)")
    fim = p[p.index.month == 12].copy()
    fim.index = fim.index.year.astype(str)
    u = p.iloc[[-1]].copy()
    u.index = [f"{MESES[um - 1]}/{ua}"]
    t = pd.concat([fim, u])
    t["Total"] = t[ORDEM].sum(axis=1)
    t = t.reset_index().rename(columns={"index": "31/12 ou mês", "data": "31/12 ou mês"})
    ui.tabela(t, "cp_tab2", moeda=[*ORDEM, "Total"], fontes=FONTE_MSC, nota="conta 1.1.1 da MSC", ordenar_padrao="(ordem original)")
    explicar("tab2")

    st.markdown("### Tabelas 3 e 4 – Caixa bruta publicada no RGF e conferência com a MSC (R\\$ milhões)")
    freq("Frequência: anual (posição em 31/12)")
    bl = d["rgf_bl"]
    bru = bl[bl["sigla"].isin(ORDEM)].pivot_table(index="exercicio", columns="sigla", values="bruta").reindex(columns=ORDEM) / MI
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Tabela 3: caixa bruta no RGF Anexo 5 (linha TOTAL, coluna a)**")
        tt = bru.reset_index().rename(columns={"exercicio": "Ano"})
        tt["Ano"] = tt["Ano"].astype(str)
        ui.tabela(tt, "cp_tab3", moeda=ORDEM, fontes=FONTE_RGF, ordenar_padrao="(ordem original)")
    with c2:
        st.markdown("**Tabela 4: MSC (conta 1.1.1 em dezembro) − RGF (caixa bruta)**")
        msc_dez = cm[(cm["mes"] == 12) & cm["sigla"].isin(ORDEM)].pivot_table(index="ano", columns="sigla", values="saldo",
                                                                               aggfunc="sum").reindex(columns=ORDEM) / MI
        dif = (msc_dez - bru).dropna(how="all").round(2).reset_index().rename(columns={"ano": "Ano", "index": "Ano"})
        dif["Ano"] = dif["Ano"].astype(str)
        ui.tabela(dif, "cp_tab4", moeda=ORDEM, fontes=(*FONTE_MSC, *FONTE_RGF), nota="zero = as duas fontes batem", ordenar_padrao="(ordem original)")
    explicar("tab34")


def _bruta_liquida(d):
    bl = d["rgf_bl"]
    st.markdown("### Gráfico 2 – Caixa bruta e líquida em 31/12 (RGF Anexo 5)")
    freq("Frequência: anual (posição em 31/12); barra clara = caixa bruta, barra escura = caixa líquida após restos a pagar")
    sel = st.multiselect("Instituições", ORDEM, default=ORDEM, key="cp_g2_sel", format_func=lambda s: f"{s} – {NOMES[s]}") or ORDEM
    fig = make_subplots(rows=len(sel), cols=1, vertical_spacing=0.06, subplot_titles=[NOMES[s] for s in sel])
    for i, s in enumerate(sel, 1):
        x = bl[bl["sigla"] == s].sort_values("exercicio")
        anos = x["exercicio"].astype(str)
        _barras_rotulo(fig, anos, x["bruta"] / MI, "Caixa bruta", COR[s], 0.4, row=i, col=1)
        _barras_rotulo(fig, anos, x["liquida"] / MI, "Caixa líquida (após restos a pagar)", COR[s], 1.0, row=i, col=1)
        v = pd.concat([x["bruta"], x["liquida"]]) / MI
        lo, hi = min(v.min(), 0), max(v.max(), 0)
        pad = (hi - lo) * 0.18 or 1
        fig.update_yaxes(range=[lo - (pad if lo < 0 else 0), hi + pad], title_text="R$ mi", row=i, col=1)
    fig = _layout(fig, altura=290 * len(sel) + 40, eixo="R$ mi")
    fig.update_layout(barmode="group", bargap=0.25, showlegend=False)
    st.caption("Barra clara = **caixa bruta** (dinheiro em conta em 31/12); barra escura = **caixa líquida** (caixa bruta "
               "menos restos a pagar, demais obrigações financeiras e restos a pagar não processados do ano). Barra "
               "escura abaixo de zero = insuficiência de caixa.")
    ui.grafico(fig, "cp_g2", *FONTE_RGF, nota="linha TOTAL do Anexo 5, 3º quadrimestre (R\\$ milhões)", valores=False)
    explicar("graf2a")
    explicar("graf2b", titulo="📖 Como ler e conferir (MP e DPE)")

    st.markdown("### Tabelas 5 e 6 – Caixa líquida em 31/12 e os casos de insuficiência de caixa (R\\$ milhões)")
    freq("Frequência: anual (posição em 31/12)")
    liq = bl[bl["sigla"].isin(ORDEM)].pivot_table(index="exercicio", columns="sigla", values="liquida").reindex(columns=ORDEM) / MI
    t5 = liq.reset_index().rename(columns={"exercicio": "Ano"})
    t5["Ano"] = t5["Ano"].astype(str)
    st.markdown("**Tabela 5: caixa líquida após os restos a pagar não processados do exercício**")
    ui.tabela(t5, "cp_tab5", moeda=ORDEM, fontes=FONTE_RGF, ordenar_padrao="(ordem original)")
    st.markdown("**Tabela 6: casos de caixa líquida negativa, com as parcelas da conta (a − (b+c+d+e) − RPNP do exercício)**")
    neg = liq.stack()
    neg = neg[neg < 0]
    linhas = []
    for (ano, s), v in neg.items():
        pp = CP.parcelas(d["rgf_estado"], s, int(ano))
        linhas.append({"Ano": str(ano), "Inst.": s, **{k: x / MI for k, x in pp.items()}, "caixa líquida": v})
    t6 = pd.DataFrame(linhas)
    ui.tabela(t6, "cp_tab6", moeda=[c for c in t6.columns if c not in ("Ano", "Inst.")], fontes=FONTE_RGF, ordenar_padrao="(ordem original)")
    explicar("tab56")


def _superavit(d):
    st.markdown("### Tabelas 7, 8 e 9 – Superávit financeiro em 31/12 (DDR) e duas conferências oficiais (R\\$ milhões)")
    freq("Frequência: anual (posição em 31/12)")
    ddr = d["ddr"]
    sup = ddr.pivot_table(index="ano", columns="sigla", values="saldo", aggfunc="sum").reindex(columns=ORDEM) / MI
    bl = d["rgf_bl"]
    liq = bl[bl["sigla"].isin(ORDEM)].pivot_table(index="exercicio", columns="sigla", values="liquida").reindex(columns=ORDEM) / MI
    fig = go.Figure()
    for s in ORDEM:
        _barras_rotulo(fig, sup.index.astype(str), sup[s], s, COR[s])
    fig = _layout(fig, 460, "Superávit financeiro em 31/12 (DDR 8.2.1.1.1) – anual")
    fig.update_layout(barmode="group", bargap=0.2)
    _folga(fig, sup.values.ravel(), 0.22)
    fig.update_traces(textangle=-90, textfont_size=10)
    ui.grafico(fig, "cp_ddr", "siconfi_msc_controle_poderes", nota="MSC de controle de dezembro (R\\$ milhões)",
               valores=False)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Tabela 7: superávit financeiro = DDR 8.2.1.1.1**")
        t7 = sup.reset_index().rename(columns={"ano": "Ano"})
        t7["Ano"] = t7["Ano"].astype(str)
        ui.tabela(t7, "cp_tab7", moeda=ORDEM, fontes=("siconfi_msc_controle_poderes",), ordenar_padrao="(ordem original)")
    with c2:
        st.markdown("**Tabela 8: DDR − caixa líquida do RGF (zero = identidade do MCASP)**")
        t8 = (sup - liq.reindex(sup.index)).round(2).reset_index().rename(columns={"ano": "Ano"})
        t8["Ano"] = t8["Ano"].astype(str)
        ui.tabela(t8, "cp_tab8", moeda=ORDEM, fontes=("siconfi_msc_controle_poderes", *FONTE_RGF), ordenar_padrao="(ordem original)")
    st.markdown("**Tabela 9: caixa líquida de 31/12/2025 dos outros Poderes somada dos RGFs × RGF em Foco (STN)**")
    rg = d["rgf_estado"]
    ap = rg[rg["sigla"].isin(ORDEM) & rg["coluna"].str.startswith("DISPONIBILIDADE DE CAIXA LÍQUIDA (APÓS")
            & (rg["exercicio"] == 2025)]
    t9 = pd.DataFrame({"Linha": ["recursos não vinculados (I)", "recursos vinculados (II)"],
                       "soma dos 5 RGFs (R$ mi)": [ap.loc[ap["conta"].str.startswith("TOTAL DOS RECURSOS NÃO VINCULADOS"), "valor"].sum() / MI,
                                                    ap.loc[ap["conta"].str.startswith("TOTAL DOS RECURSOS VINCULADOS"), "valor"].sum() / MI],
                       "RGF em Foco 3º quad. 2025 (R$ mi)": [-5.44, 284.7]})
    ui.tabela(t9, "cp_tab9", moeda=["soma dos 5 RGFs (R$ mi)", "RGF em Foco 3º quad. 2025 (R$ mi)"], fontes=FONTE_RGF,
              nota="RGF em Foco – Estados e DF, 3º quadrimestre de 2025, Tabela 12 (STN)", ordenar_padrao="(ordem original)")
    explicar("tab789")


def _vinculacao(d, ua, um):
    cf = CP.caixa_por_linha(d["caixa_fonte"])
    cf["quando"] = np.where(cf["mes"] == 12, cf["ano"].astype(str), f"{MESES[um - 1]}/{str(ua)[2:]}")
    cf = cf[(cf["mes"] == 12) | ((cf["ano"] == ua) & (cf["mes"] == um))]
    grupos = [g for g in [*CP.LINHAS_A5, "fonte sem linha no mapeamento"] if g in set(cf["linha"])]
    cor_g = dict(zip(grupos, [G.CORES[0], G.CORES[6], G.CORES[3], G.CORES[2], G.CORES[7], G.OUTROS, "#5b616b", "#000"]))
    st.markdown("### Gráfico 3 – Saldo em conta por vinculação de recursos (linhas do RGF Anexo 5)")
    freq("Frequência: anual (31/12, desde 2022) e, na última barra, mensal (último mês entregue)")
    s = st.radio("Instituição", ORDEM, horizontal=True, key="cp_g3_inst", format_func=lambda x: f"{x} – {NOMES[x]}")
    x = cf[cf["sigla"] == s].groupby(["quando", "linha"], as_index=False)["saldo"].sum()
    ordem_q = sorted(x["quando"].unique(), key=lambda q: (len(q) > 4, q))
    fig = go.Figure()
    for g in grupos:
        v = x[x["linha"] == g].set_index("quando")["saldo"].reindex(ordem_q).fillna(0) / MI
        fig.add_bar(x=ordem_q, y=v, name=g, marker_color=cor_g[g], text=[_br(a) if abs(a) >= 0.05 else "" for a in v],
                    textposition="inside", insidetextanchor="middle", textangle=0, textfont=dict(size=11),
                    hovertemplate=f"{g}<br>%{{x}}: R$ %{{y:,.2f}} mi<extra></extra>")
    tot = x.groupby("quando")["saldo"].sum().reindex(ordem_q) / MI
    fig.add_scatter(x=ordem_q, y=tot, mode="text", text=[f"<b>total {_br(v)}</b>" for v in tot], textposition="top center",
                    showlegend=False, hoverinfo="skip")
    fig = _layout(fig, 520, f"{NOMES[s]}: caixa bruta por linha do Anexo 5")
    fig.update_layout(barmode="relative", bargap=0.35, uniformtext=dict(minsize=9, mode="hide"))
    fig.update_yaxes(range=[min(0, x["saldo"].min() / MI * 1.2), tot.max() * 1.15 if len(tot) else 1])
    ui.grafico(fig, "cp_g3", *FONTE_MSC, nota="conta 1.1.1 por fonte, mapeamento oficial MSC → RGF Anexo 5 (R\\$ milhões)",
               valores=False)
    explicar("graf3")

    st.markdown("### Tabelas 10 e 11 – Saldo em conta por linha do Anexo 5 e por exercício da fonte (R\\$ milhões)")
    freq("Frequência: anual (31/12) e, na última linha de cada instituição, mensal (último mês entregue)")
    t10 = cf.pivot_table(index=["sigla", "quando"], columns="linha", values="saldo", aggfunc="sum").fillna(0) / MI
    t10 = t10.reindex(columns=grupos).reset_index().rename(columns={"sigla": "Inst.", "quando": "31/12 ou mês"})
    t10["Inst."] = pd.Categorical(t10["Inst."], ORDEM)
    t10 = t10.sort_values(["Inst.", "31/12 ou mês"], key=lambda c: c if c.name == "Inst." else c.str.len() * 10000 + c.str[:4].map(lambda z: int(z) if z.isdigit() else 0))
    t10["Inst."] = t10["Inst."].astype(str)
    st.markdown("**Tabela 10: linhas do Anexo 5 (valores do Gráfico 3)**")
    ui.tabela(t10, "cp_tab10", moeda=grupos, fontes=FONTE_MSC, ordenar_padrao="(ordem original)")
    nv = cf[cf["linha"] == "Total dos recursos não vinculados (I)"]
    t11 = nv.pivot_table(index=["sigla", "quando"], columns="exercicio_fonte", values="saldo", aggfunc="sum").fillna(0) / MI
    t11 = t11.reset_index().rename(columns={"sigla": "Inst.", "quando": "31/12 ou mês"})
    st.markdown("**Tabela 11: não vinculados (I) por exercício da fonte (1º dígito: 1 = corrente; 2 = anteriores)**")
    ui.tabela(t11, "cp_tab11", moeda=[c for c in t11.columns if c not in ("Inst.", "31/12 ou mês")], fontes=FONTE_MSC, ordenar_padrao="(ordem original)")
    explicar("tab1011")


def _devolucoes(d, ua, um):
    an = d["anual"]
    st.markdown("### Gráfico 4 – Devoluções de duodécimos ao Tesouro Estadual por ano (conta 3.5.1.1.2.09)")
    freq(f"Frequência: anual (soma dos meses do ano; {ua} só até {MESES[um - 1]})")
    piv = an.pivot_table(index="ano", columns="sigla", values="devolucao", aggfunc="sum").reindex(columns=ORDEM).fillna(0) / MI
    anos = [str(a) if a < ua else f"{a} (até {MESES[um - 1]})" for a in piv.index]
    fig = go.Figure()
    for s in ORDEM:
        _barras_rotulo(fig, anos, piv[s], s, COR[s], zero_vazio=True)
    fig.add_vrect(x0=-0.5, x1=list(piv.index).index(2022) + 0.5, fillcolor="rgba(154,165,177,0.18)", line_width=0,
                  annotation_text="MS ainda não usava esta conta (2019–2022)", annotation_position="top left",
                  annotation_font=dict(size=11, color="#5b616b"))
    fig = _layout(fig, 460)
    fig.update_layout(barmode="group", bargap=0.2)
    _folga(fig, piv.values.ravel())
    fig.update_traces(selector=dict(type="bar"), textangle=0)
    st.caption("Instituição sem barra no ano = nenhum lançamento na conta (zero).")
    ui.grafico(fig, "cp_g4", *FONTE_MSC, nota="VPD 3.5.1.1.2.09, débitos − créditos, soma dos meses (R\\$ milhões)",
               valores=False)
    explicar("graf4")

    st.markdown("### Tabela 12 – Devoluções ao Tesouro, mês a mês, conferidas com o Executivo (R\\$ milhões)")
    freq("Frequência: mensal (só os meses com lançamento)")
    dm = d["dev_mes"].copy()
    dm.insert(0, "Mês", [f"{MESES[m - 1]}/{a}" for a, m in zip(dm["ano"], dm["mes"])])
    dm = dm.drop(columns=["ano", "mes"])
    num = [c for c in dm.columns if c != "Mês"]
    dm[num] = dm[num] / MI
    ui.tabela(dm, "cp_tab12", moeda=num, fontes=FONTE_MSC,
              nota="Poderes: VPD 3.5.1.1.2.09 (débitos − créditos); Executivo: VPA 4.5.1.1.2.09 (créditos − débitos)", ordenar_padrao="(ordem original)")
    explicar("tab12")

    st.markdown("### Tabelas 13 a 17 – Duodécimos recebidos e devolvidos por ano (R\\$ milhões)")
    freq(f"Frequência: anual (soma dos movimentos mensais; {ua} só até {MESES[um - 1]})")
    s = st.radio("Instituição", ORDEM, horizontal=True, key="cp_t13_inst", format_func=lambda x: f"{x} – {NOMES[x]}")
    t = an[an["sigla"] == s].sort_values("ano")
    t = pd.DataFrame({"Ano": t["ano"].astype(str), "créditos 4.5.1.1.2.02 (recebido)": t["recebido"] / MI,
                      "débitos 4.5.1.1.2.02 (estornos)": t["estornos"] / MI,
                      "saldo 4.5.1.1.2.02 em 31/12": t["saldo_vpa"] / MI,
                      "devolução 3.5.1.1.2.09": t["devolucao"] / MI,
                      "repasse concedido 3.5.1.1.2.02": t["concedido"] / MI})
    ui.tabela(t, f"cp_t13_{s}", moeda=[c for c in t.columns if c != "Ano"], ordenar_padrao="(ordem original)", fontes=FONTE_MSC)
    explicar("tab1315")
    explicar("tab1617", titulo="📖 Como ler e conferir (MP e DPE)")

    st.markdown("### Tabelas 18 e 19 – Estornos do duodécimo recebido acima de R\\$ 1 milhão (R\\$ milhões)")
    freq("Frequência: mensal (só os meses com débitos acima de R\\$ 1 milhão)")
    mv = d["movimentos"]
    rep = mv[(mv["conta_contabil"] == "451120200") & mv["sigla"].isin(ORDEM)]
    rep = rep.groupby(["sigla", "ano", "mes"], as_index=False)[["debito", "credito"]].sum()
    est = rep[rep["debito"] > MI].copy()
    info = {("ALEMS", 2019, 1): "SES-MS e Capital News (22/01/2019): devolução de R$ 11 mi pela ALEMS, entregue na "
                                "governadoria; errata do Midiamax: \"Governo não suplementou R$ 12,3 milhões para Alems, "
                                "verba foi devolvida\""}
    est["informação externa"] = [info.get((a, b, c), "") for a, b, c in zip(est["sigla"], est["ano"], est["mes"])]
    est["sigla"] = pd.Categorical(est["sigla"], ORDEM)
    est = est.sort_values(["sigla", "ano", "mes"])
    t18 = pd.DataFrame({"Inst.": est["sigla"].astype(str), "Mês": [f"{MESES[m - 1]}/{a}" for a, m in zip(est["ano"], est["mes"])],
                        "débitos do mês": est["debito"] / MI, "créditos do mês": est["credito"] / MI,
                        "informação externa": est["informação externa"]})
    ui.tabela(t18, "cp_tab18", moeda=["débitos do mês", "créditos do mês"], fontes=FONTE_MSC,
              nota="VPA 4.5.1.1.2.02 (repasse recebido)", ordenar_padrao="(ordem original)")
    explicar("tab18")

    st.markdown("### Tabela 20 – Uso, por MS, das contas de devolução de duodécimo criadas pela STN em 2023")
    freq("Frequência: anual")
    u = d["contas_stn"]
    if u.empty:
        st.success("Tabela vazia: MS não usa as contas 2.1.8.9.2.01.07, 4.5.1.2.2.02.07 e 4.5.1.2.2.01.04, nem a VPD "
                   "3.5.1.2.2.01.xx do roteiro da Nota Técnica 57145/2022, em nenhum mês da MSC.", icon="✅")
    else:
        ui.tabela(u.assign(valor=u["valor"] / MI), "cp_tab20", moeda=["valor"], fontes=FONTE_MSC, ordenar_padrao="(ordem original)")
    explicar("tab20")

    st.markdown("### Gráfico 5 – Superávit de duodécimos em 31/12 e devolução no ano seguinte")
    freq("Frequência: anual (superávit = posição em 31/12 do ano anterior; devolução = soma dos meses do ano)")
    ddr = d["ddr"]
    s500 = ddr[ddr["fonte_recursos"].astype(str).isin(["1500", "2500"])].groupby(["sigla", "ano"])["saldo"].sum() / MI
    s500 = s500.rename(index=lambda a: a + 1, level="ano")
    comp = pd.DataFrame({"superávit fonte 500 (DDR) em 31/12 do ano anterior": s500,
                         "devolução no ano (3.5.1.1.2.09)": an.set_index(["sigla", "ano"])["devolucao"] / MI}).fillna(0)
    comp = comp[comp.index.get_level_values("ano") >= 2023]
    sel = st.multiselect("Instituições", ORDEM, default=ORDEM, key="cp_g5_sel") or ORDEM
    fig = make_subplots(rows=len(sel), cols=1, vertical_spacing=0.07, subplot_titles=[NOMES[x] for x in sel])
    for i, s in enumerate(sel, 1):
        t = comp.loc[s] if s in comp.index.get_level_values(0) else pd.DataFrame(columns=comp.columns)
        anos = [str(a) for a in t.index]
        _barras_rotulo(fig, anos, t.iloc[:, 0], comp.columns[0], COR[s], 0.4, row=i, col=1)
        _barras_rotulo(fig, anos, t.iloc[:, 1], comp.columns[1], COR[s], 1.0, row=i, col=1)
        v = t.values.ravel() if len(t) else np.array([0, 1])
        lo, hi = min(v.min(), 0), max(v.max(), 1)
        pad = (hi - lo) * 0.2
        fig.update_yaxes(range=[lo - (pad if lo < 0 else 0), hi + pad], title_text="R$ mi", row=i, col=1)
    fig = _layout(fig, 270 * len(sel) + 40, eixo="R$ mi")
    fig.update_layout(barmode="group", showlegend=False, bargap=0.3)
    st.caption("Barra clara = superávit de duodécimos (DDR, fontes 1500 e 2500) em 31/12 do ano anterior; barra escura = "
               "devolução no ano (VPD 3.5.1.1.2.09). Eixo: ano da devolução.")
    ui.grafico(fig, "cp_g5", "siconfi_msc_controle_poderes", *FONTE_MSC, nota="R\\$ milhões", valores=False)
    explicar("graf5")
    st.markdown("**Tabela 21 – Superávit de duodécimos (DDR, fonte 500) e devolução no ano seguinte (R\\$ milhões)**")
    freq("Frequência: anual")
    t21 = comp.reset_index().rename(columns={"sigla": "Inst.", "ano": "Ano da devolução"})
    t21["Inst."] = pd.Categorical(t21["Inst."], ORDEM)
    t21 = t21.sort_values(["Inst.", "Ano da devolução"])
    t21["Inst."] = t21["Inst."].astype(str)
    t21["Ano da devolução"] = t21["Ano da devolução"].astype(str)
    ui.tabela(t21, "cp_tab21", moeda=list(comp.columns), fontes=("siconfi_msc_controle_poderes", *FONTE_MSC), ordenar_padrao="(ordem original)")
    explicar("tab21")


def _executivo(d, ua, um):
    cm = d["caixa_mensal"]
    ex = cm[cm["sigla"].isin(["GOV", "RPPS"])].pivot_table(index="data", columns="sigla", values="saldo", aggfunc="sum").reindex(
        columns=["GOV", "RPPS"]).fillna(0) / 1e9
    ex["Total"] = ex.sum(axis=1)
    bl = d["rgf_bl"]
    e = bl[bl["sigla"] == "EXEC"].set_index("exercicio").sort_index()
    st.markdown("### Gráfico 6 – Disponibilidade de caixa do Poder Executivo de MS")
    freq(f"Frequência: mensal à esquerda (jan/2019 a {MESES[um - 1]}/{ua}) e anual em 31/12 à direita "
         f"({int(e.index.min())} a {int(e.index.max())})")
    fig = make_subplots(rows=1, cols=2, column_widths=[0.52, 0.48], horizontal_spacing=0.07,
                        subplot_titles=["Caixa bruta no fim de cada mês (MSC) – mensal",
                                        "Caixa bruta e líquida em 31/12 (RGF Anexo 5) – anual"])
    fig.add_scatter(x=ex.index, y=ex["Total"], mode="lines", line=dict(color=COR["EXEC"], width=2.5),
                    name="Total do Executivo (10111 + 10112)", row=1, col=1,
                    hovertemplate="Total: R$ %{y:,.2f} bi<extra></extra>")
    fig.add_scatter(x=ex.index, y=ex["RPPS"], mode="lines", line=dict(color=COR["RPPS"], width=1.5),
                    name="dos quais RPPS (10112)", row=1, col=1, hovertemplate="RPPS: R$ %{y:,.2f} bi<extra></extra>")
    dz = ex["Total"][ex.index.month == 12]
    fig.add_scatter(x=dz.index, y=dz, mode="markers+text", marker=dict(size=8, color=COR["EXEC"], line=dict(color="white", width=1.5)),
                    text=[_br(v, 2) for v in dz], textposition="bottom center", textfont=dict(size=10),
                    name="31/12", showlegend=False, row=1, col=1, hovertemplate="31/12/%{x|%Y}: R$ %{y:,.2f} bi<extra></extra>")
    anos = e.index.astype(str)
    _barras_rotulo(fig, anos, e["bruta"] / 1e9, "Caixa bruta", COR["EXEC"], 0.35, casas=2, row=1, col=2, ang=-90)
    _barras_rotulo(fig, anos, e["liquida"] / 1e9, "Caixa líquida (após restos a pagar)", COR["EXEC"], 1.0, casas=2,
                   row=1, col=2, ang=-90)
    v = pd.concat([e["bruta"], e["liquida"]]) / 1e9
    fig.update_yaxes(range=[min(v.min(), 0) * 1.35, v.max() * 1.2], row=1, col=2)
    fig.update_yaxes(rangemode="tozero", row=1, col=1)
    fig = _layout(fig, 600, eixo="R$ bilhões", legenda_baixo=True)
    fig.update_layout(barmode="group", bargap=0.2, hovermode="closest")
    ui.grafico(fig, "cp_g6", "siconfi_msc_poderes", "siconfi_rgf_a5_poderes",
               nota="MSC: conta 1.1.1, PO 10111 e 10112; RGF Anexo 5 do Executivo, linha do total (R\\$ bilhões)",
               valores=False)
    explicar("graf6")

    st.markdown("### Tabela 22 – Disponibilidade de caixa do Poder Executivo: MSC e RGF (R\\$ bilhões)")
    freq("Frequência: anual (posição em 31/12) e, na última linha, mensal (último mês entregue)")
    fim = ex[ex.index.month == 12].copy()
    fim.index = fim.index.year
    t = pd.DataFrame({"MSC: Governo (10111)": fim["GOV"], "MSC: RPPS (10112)": fim["RPPS"], "MSC: total": fim["Total"],
                      "RGF: caixa bruta": e["bruta"] / 1e9, "RGF: caixa líquida": e["liquida"] / 1e9}).sort_index()
    t["MSC − RGF"] = t["MSC: total"] - t["RGF: caixa bruta"]
    t.index = t.index.astype(str)
    u = ex.iloc[[-1]].rename(columns={"GOV": "MSC: Governo (10111)", "RPPS": "MSC: RPPS (10112)", "Total": "MSC: total"})
    u.index = [f"{MESES[um - 1]}/{ua}"]
    t = pd.concat([t, u]).reset_index().rename(columns={"index": "31/12 ou mês"})
    ui.tabela(t, "cp_tab22", moeda=[c for c in t.columns if c != "31/12 ou mês"], fontes=(*FONTE_MSC, *FONTE_RGF), ordenar_padrao="(ordem original)")
    explicar("tab22")

    st.markdown("### Gráfico 6B – Caixa do Executivo por vinculação: recursos não vinculados e vinculados (RGF Anexo 5)")
    freq("Frequência: anual (posição em 31/12)")
    rg = d["rgf_estado"]
    r = rg[rg["sigla"] == "EXEC"]
    cu = r["conta"].str.upper()
    r = r.assign(grupo=np.select([cu.str.startswith("TOTAL DOS RECURSOS NÃO VINCULADOS"),
                                  cu.str.startswith("TOTAL DOS RECURSOS VINCULADOS")],
                                 ["Não vinculados (I)", "Vinculados (II + III)"], ""))
    r = r[r["grupo"] != ""]
    # 2015: o Siconfi tem dois modelos com os mesmos valores; usa-se o antigo ("Total dos Recursos …")
    r = r[~((r["exercicio"] == 2015) & r["conta"].str.contains(r"\(", regex=True))]
    cl = r["coluna"].str.upper()
    br = r[cl.str.startswith("DISPONIBILIDADE DE CAIXA BRUTA")].groupby(["exercicio", "grupo"])["valor"].sum()
    an_ = r[cl.str.startswith("DISPONIBILIDADE DE CAIXA LÍQUIDA") & ~cl.str.contains("APÓS")].groupby(["exercicio", "grupo"])["valor"].sum()
    rp = r[cl.str.startswith("RESTOS A PAGAR EMPENHADOS E NÃO LIQUIDADOS DO EXERCÍCIO")].groupby(["exercicio", "grupo"])["valor"].sum()
    vg = pd.DataFrame({"bruta": br, "liquida": an_ - rp.reindex(an_.index).fillna(0)}).reset_index()
    med = st.radio("Medida", ["Caixa líquida (após restos a pagar)", "Caixa bruta"], horizontal=True, key="cp_g6b_med")
    col = "liquida" if med.startswith("Caixa líquida") else "bruta"
    fig = go.Figure()
    for g, c in [("Não vinculados (I)", G.CORES[0]), ("Vinculados (II + III)", G.CORES[1])]:
        x = vg[vg["grupo"] == g]
        _barras_rotulo(fig, x["exercicio"].astype(str), x[col] / 1e9, g, c, casas=2)
    fig = _layout(fig, 440, f"Poder Executivo: {med.lower()} por vinculação – anual", eixo="R$ bilhões")
    fig.update_layout(barmode="group", bargap=0.2)
    _folga(fig, vg[col] / 1e9, 0.25)
    fig.update_traces(textangle=-90)
    ui.grafico(fig, "cp_g6b", *FONTE_RGF, nota="RGF Anexo 5 do Executivo: linhas I (não vinculados) e II + III "
                                               "(vinculados, inclusive RPPS); R\\$ bilhões", valores=False)
    with st.expander("📖 O que são recursos vinculados e não vinculados", expanded=False):
        st.markdown(
            "- **Vinculados:** dinheiro que a lei, a Constituição ou um contrato manda gastar numa finalidade específica "
            "(FUNDEB, SUS, convênios, operações de crédito, alienação de bens, fundos, RPPS). Pela LRF, art. 8º, "
            "parágrafo único, só pode ser usado nessa finalidade, *ainda que em exercício diverso daquele em que ocorrer "
            "o ingresso*.\n"
            "- **Não vinculados:** sobretudo a receita de impostos (ICMS, IPVA, ITCD, FPE) – fonte 500 da Portaria STN "
            "710/2021. Daqui também saem os mínimos de saúde e educação (identificados por código de acompanhamento) e "
            "os duodécimos dos Poderes.\n"
            "- **Por que separar:** a LRF (art. 50, I) exige escrituração individualizada por vinculação e o Anexo 5 "
            "apura a suficiência de caixa fonte a fonte: sobra num recurso vinculado não cobre falta nos não vinculados. "
            "No PCASP, o controle é feito nas contas de Disponibilidade por Destinação de Recursos (DDR, 8.2.1.1), e o "
            "MCASP (Parte I, Fonte ou Destinação de Recursos) define a classificação.\n"
            "- **Onde conferir:** RGF do 3º quadrimestre publicado pela SEFAZ-MS (sefaz.ms.gov.br › Lei de "
            "Responsabilidade Fiscal), Anexo 5, linhas TOTAL DOS RECURSOS NÃO VINCULADOS (I), VINCULADOS (II) e "
            "VINCULADOS AO RPPS (III).")


def _metodologia(d):
    st.markdown("### Como os dados foram obtidos e tratados")
    m = d["meta"]
    st.markdown(f"""
1. **Download (API do Siconfi).** Os scripts `siconfi_download.py` e `siconfi_atualizar.py` (repositório ppn_0001,
   pasta `codigos/siconfi-baixar-atualizar`) baixam a API de dados abertos do Tesouro Nacional
   (`apidatalake.tesouro.gov.br/ords/siconfi/tt/`), respeitando o limite de 1 consulta por segundo e a paginação de
   5.000 linhas (`hasMore`/`offset`). O `siconfi_atualizar.py` consulta o `/extrato_entregas` e baixa só o que foi
   entregue ou retificado desde a última execução. Escopo: União, 27 UFs, os 79 municípios de MS e as capitais.
2. **Endpoints usados aqui.** `/msc_patrimonial` (classes 1 a 4: saldos finais e movimentos do mês),
   `/msc_controle` (classe 8, dezembro: DDR), `/rgf` (Anexo 5, 3º quadrimestre ou 2º semestre) e `/extrato_entregas`.
3. **Extração para o painel.** `python coletar.py --caixa-poderes` lê aquela base (~2,6 GB) e grava em
   `dados/dashboard/caixa_poderes/` só as tabelas usadas (alguns MB): saldos da conta 1.1.1 por mês e Poder/órgão,
   caixa por fonte (31/12), movimentos das contas de repasse e devolução, DDR de dezembro, linhas do RGF Anexo 5 e,
   para os municípios, a conta 1.1.1 por mês e as linhas de total do Anexo 5. Matriz agregada mensal (MSCC) apenas;
   a matriz de encerramento (MSCE) fica de fora.
4. **Separação das instituições.** Na MSC, pelo código de Poder/órgão: 20211 ALEMS, 20212 TCE, 30390 TJ, 50511 MP,
   60611 DPE, 10111 Governo Estadual e 10112 RPPS. No RGF, pelo parâmetro `co_poder` e pelo nome da instituição
   (ALEMS e TCE são ambos Legislativo, L).
5. **Fórmulas (todas oficiais).** Saldo em conta = débitos − créditos da conta 1.1.1 no fim do mês. Caixa líquida =
   caixa líquida antes dos restos a pagar não processados − esses restos a pagar (MDF, Anexo 5). Superávit
   financeiro = saldo credor da DDR 8.2.1.1.1 (MCASP Parte IV, 3.5.3.3). Devolução = débitos − créditos da VPD
   3.5.1.1.2.09 do Poder, conferida com os créditos − débitos da VPA 4.5.1.1.2.09 do Executivo. Linhas do Anexo 5 =
   mapeamento oficial MSC → RGF pelos três últimos dígitos da fonte (Portaria STN 710/2021).
6. **Conferências.** MSC × RGF (Tabela 4), DDR × caixa líquida (Tabela 8), soma dos RGFs × RGF em Foco (Tabela 9),
   devolução do Poder × recebimento do Executivo (Tabela 12).

**Última extração:** {m.get('gerado_em', '–').replace('T', ' ')} · último mês da MSC: {m.get('ultimo_mes_msc', '–')}.
""")
    explicar("fontes", aberto=False, titulo="🔎 De onde vêm os dados e como qualquer pessoa pode conferi-los")
    explicar("metodo", titulo="🧪 O método em uma página")
    explicar("glossario", titulo="🔤 Glossário da análise")

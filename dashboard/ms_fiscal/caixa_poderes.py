"""Saldos em conta e devoluções de duodécimos dos Poderes e órgãos de MS, e disponibilidades dos 79 municípios.

Os dados vêm da base local do Siconfi mantida pelos scripts `siconfi_download.py` e `siconfi_atualizar.py` (repositório
ppn_0001, pasta codigos/siconfi-baixar-atualizar), que baixam a API de dados abertos do Tesouro Nacional
(apidatalake.tesouro.gov.br/ords/siconfi/tt/) para `<GOOGLE_DRIVE_DIR>/dados-gd/fiscal/siconfi`. Aquela base tem
~2,6 GB (União, 27 UFs e municípios); este módulo extrai dela só o que o painel usa e grava tabelas pequenas em
`dados/dashboard/caixa_poderes/`, que vão para o repositório.

A metodologia é a do notebook ppn_0001/notebooks/devolucoes-saldos-poderes-ms.ipynb (prefixo DVSC) e da apresentação
"Devoluções de duodécimos e saldos em conta dos Poderes de MS": só contas e linhas oficiais (PCASP, MCASP, MDF).

    python coletar.py --caixa-poderes                     # base em $SICONFI_BASE ou $GOOGLE_DRIVE_DIR/dados-gd/fiscal/siconfi
    python coletar.py --caixa-poderes --base /caminho/da/base
"""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.compute as pc
import pyarrow.dataset as ds
import requests

from .config import DIR_DADOS, USER_AGENT

log = logging.getLogger(__name__)
DIR = DIR_DADOS / "caixa_poderes"
COD_MS = 50
ANO_INICIAL_MSC = 2019

# ------------------------------------------------------------------ códigos oficiais
# Poder/órgão da MSC (Portaria STN 642/2019 e IPC 00 da STN): 1º dígito = Poder, 2º/3º = esfera, últimos = órgão
PODERES = {"20211": "ALEMS", "20212": "TCE", "30390": "TJ", "50511": "MP", "60611": "DPE"}
EXECUTIVO = {"10111": "Governo Estadual", "10112": "RPPS Estadual"}
NOMES = {"ALEMS": "Assembleia Legislativa", "TCE": "Tribunal de Contas", "TJ": "Tribunal de Justiça",
         "MP": "Ministério Público", "DPE": "Defensoria Pública", "EXEC": "Poder Executivo"}
ORDEM = ["ALEMS", "TCE", "TJ", "MP", "DPE"]
# Poder do RGF (co_poder) e trecho do nome da instituição
RGF_PODER = {"ALEMS": ("L", "Assembleia"), "TCE": ("L", "Tribunal de Contas"), "TJ": ("J", "Justiça"),
             "MP": ("M", "Ministério Público"), "DPE": ("D", "Defensoria"), "EXEC": ("E", "Governo")}
# Contas da MSC usadas (PCASP federação, 9 dígitos)
CONTAS_MOV = {"351120900": "VPD 3.5.1.1.2.09 – devolução de transferências recebidas (Poder/órgão)",
              "451120900": "VPA 4.5.1.1.2.09 – devolução de transferências concedidas (Executivo)",
              "451120200": "VPA 4.5.1.1.2.02 – repasse recebido (duodécimo)",
              "351120200": "VPD 3.5.1.1.2.02 – repasse concedido"}
CONTAS_STN = {"218920107": "2.1.8.9.2.01.07 Saldos de duodécimos a devolver (passivo, desde 2023)",
              "451220207": "4.5.1.2.2.02.07 Devolução de repasse concedido (2023-2025)",
              "451220104": "4.5.1.2.2.01.04 Devolução de repasse concedido (desde 2026)"}
# Municípios: Poder/órgão da MSC na esfera municipal
PO_MUNICIPIO = {"10131": "Prefeitura (Executivo)", "10132": "RPPS municipal", "20231": "Câmara Municipal"}


def pasta_base(base: str | Path | None = None) -> Path:
    """Base do Siconfi: argumento, $SICONFI_BASE ou $GOOGLE_DRIVE_DIR/dados-gd/fiscal/siconfi."""
    if base:
        return Path(base)
    if os.environ.get("SICONFI_BASE"):
        return Path(os.environ["SICONFI_BASE"])
    try:  # .env opcional na raiz do repositório (não versionado)
        from dotenv import load_dotenv
        load_dotenv(DIR_DADOS.parents[1] / ".env")
    except ImportError:
        pass
    if os.environ.get("GOOGLE_DRIVE_DIR"):
        return Path(os.environ["GOOGLE_DRIVE_DIR"]) / "dados-gd" / "fiscal" / "siconfi"
    raise FileNotFoundError("Base do Siconfi não encontrada: use --base, SICONFI_BASE ou GOOGLE_DRIVE_DIR.")


def _ler(base: Path, endpoint: str, filtro, colunas: list[str]) -> pd.DataFrame:
    return ds.dataset(base / endpoint, format="parquet").to_table(filter=filtro, columns=colunas).to_pandas()


def _mov(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["debito"] = np.where(df["natureza_conta"] == "D", df["valor"], 0.0)
    df["credito"] = np.where(df["natureza_conta"] == "C", df["valor"], 0.0)
    return df


# ------------------------------------------------------------------ preparação (roda localmente)
def preparar(base: str | Path | None = None, destino: Path = DIR) -> dict[str, int]:
    """Extrai da base do Siconfi as tabelas do painel. Devolve {arquivo: linhas}."""
    base = pasta_base(base)
    destino.mkdir(parents=True, exist_ok=True)
    out: dict[str, pd.DataFrame] = {}

    # 1. extrato de entregas do Estado (o que MS entregou e quando)
    ex = pd.read_parquet(base / "extrato_entregas.parquet")
    ex = ex[ex["cod_ibge"] == COD_MS]
    msc_ent = ex[ex["entregavel"] == "MSC Agregada"]
    n_inst = msc_ent.groupby(["exercicio", "periodo"])["instituicao"].nunique().reset_index(name="instituicoes")
    out["entregas_msc"] = n_inst
    rgf3 = ex[(ex["entregavel"] == "Relatório de Gestão Fiscal") & (ex["periodo"] == 3)]
    out["entregas_rgf"] = rgf3.groupby("exercicio")["instituicao"].nunique().reset_index(name="instituicoes")

    # 2. MSC patrimonial do Estado (contas usadas), só a matriz agregada mensal (MSCC)
    f = ((pc.field("cod_ibge") == COD_MS) & (pc.field("tipo_matriz") == "MSCC")
         & (pc.field("exercicio") >= ANO_INICIAL_MSC))
    cols = ["conta_contabil", "poder_orgao", "fonte_recursos", "exercicio", "mes_referencia", "valor", "natureza_conta",
            "tipo_valor"]
    msc = _ler(base, "msc_patrimonial", f, cols)
    # último mês: o mais recente presente na base com o saldo das seis instituições (Governo e os cinco Poderes)
    am = msc[msc["tipo_valor"] == "ending_balance"].groupby(["exercicio", "mes_referencia"])["poder_orgao"].nunique()
    ult_ano, ult_mes = (int(v) for v in am[am >= 6].index.max())
    msc = msc[(msc["exercicio"] * 100 + msc["mes_referencia"]) <= ult_ano * 100 + ult_mes]
    msc = msc.rename(columns={"exercicio": "ano", "mes_referencia": "mes"})
    msc["conta_contabil"] = msc["conta_contabil"].astype(str)
    msc["poder_orgao"] = msc["poder_orgao"].astype(str)
    sig = msc["poder_orgao"].map(PODERES)
    msc["sigla"] = sig

    # 2a. saldo em conta (1.1.1) no fim de cada mês: Poderes/órgãos e Executivo (Governo e RPPS)
    cx = msc[(msc["tipo_valor"] == "ending_balance") & msc["conta_contabil"].str.startswith("111")].copy()
    cx["saldo"] = np.where(cx["natureza_conta"] == "D", cx["valor"], -cx["valor"])
    cx_po = cx[cx["poder_orgao"].isin([*PODERES, *EXECUTIVO])]
    cm = cx_po.groupby(["ano", "mes", "poder_orgao"], as_index=False)["saldo"].sum()
    cm["sigla"] = cm["poder_orgao"].map({**PODERES, "10111": "GOV", "10112": "RPPS"})
    out["caixa_mensal"] = cm[["ano", "mes", "poder_orgao", "sigla", "saldo"]]
    # 2b. caixa por fonte de recursos (31/12 desde 2022 e último mês), base do Gráfico 3
    cf = cx[cx["sigla"].notna() & (cx["ano"] >= 2022) & ((cx["mes"] == 12) | ((cx["ano"] == ult_ano) & (cx["mes"] == ult_mes)))]
    out["caixa_fonte"] = cf.groupby(["sigla", "ano", "mes", "fonte_recursos"], as_index=False)["saldo"].sum()
    # 2c. aplicações temporárias (1.1.4): conferência de que os Poderes não guardam caixa fora da 1.1.1
    ap = msc[(msc["tipo_valor"] == "ending_balance") & msc["conta_contabil"].str.startswith("114")
             & msc["poder_orgao"].isin([*PODERES, "10112"])].copy()
    ap["saldo"] = np.where(ap["natureza_conta"] == "D", ap["valor"], -ap["valor"])
    out["aplicacoes"] = ap.groupby(["ano", "mes", "poder_orgao"], as_index=False)["saldo"].sum()
    # 2d. movimentos do mês nas contas de repasse e devolução
    mv = _mov(msc[(msc["tipo_valor"] == "period_change") & msc["conta_contabil"].isin(CONTAS_MOV)])
    mv = mv[mv["sigla"].notna() | ((mv["poder_orgao"] == "10111") & (mv["conta_contabil"] == "451120900"))]
    out["movimentos"] = mv.groupby(["ano", "mes", "poder_orgao", "conta_contabil"], as_index=False)[["debito", "credito"]].sum()
    out["movimentos"]["sigla"] = out["movimentos"]["poder_orgao"].map({**PODERES, "10111": "EXEC"})
    # 2e. contas de devolução criadas pela STN em 2023 (uso por MS)
    uso = msc[msc["conta_contabil"].isin(CONTAS_STN) | (msc["conta_contabil"].str.startswith("3512201") & msc["sigla"].notna())]
    uso = uso[uso["valor"] != 0]
    out["contas_stn"] = uso.groupby(["conta_contabil", "poder_orgao", "ano"], as_index=False)["valor"].sum()

    # 3. MSC de controle de dezembro: DDR 8.2.1.1.1 (superávit financeiro por fonte)
    f = ((pc.field("cod_ibge") == COD_MS) & (pc.field("tipo_matriz") == "MSCC") & (pc.field("mes_referencia") == 12)
         & (pc.field("tipo_valor") == "ending_balance") & (pc.field("exercicio") >= ANO_INICIAL_MSC))
    ddr = _ler(base, "msc_controle", f, ["conta_contabil", "poder_orgao", "fonte_recursos", "exercicio", "valor",
                                         "natureza_conta"])
    ddr = ddr[ddr["conta_contabil"].astype(str).str.startswith("82111")]
    ddr["sigla"] = ddr["poder_orgao"].astype(str).map(PODERES)
    ddr = ddr[ddr["sigla"].notna()]
    ddr["saldo"] = np.where(ddr["natureza_conta"] == "C", ddr["valor"], -ddr["valor"])
    out["ddr"] = ddr.rename(columns={"exercicio": "ano"}).groupby(["sigla", "ano", "fonte_recursos"], as_index=False)["saldo"].sum()

    # 4. RGF Anexo 5 (3º quadrimestre) do Estado, por instituição
    f = (pc.field("cod_ibge") == COD_MS) & (pc.field("anexo") == "RGF-Anexo 05") & (pc.field("periodo") == 3)
    rgf = _ler(base, "rgf", f, ["exercicio", "co_poder", "instituicao", "conta", "coluna", "valor"])
    rgf["sigla"] = None
    for s, (poder, trecho) in RGF_PODER.items():
        rgf.loc[(rgf["co_poder"] == poder) & rgf["instituicao"].str.contains(trecho), "sigla"] = s
    rgf = rgf[rgf["sigla"].notna() & ((rgf["exercicio"] >= 2017) | (rgf["sigla"] == "EXEC"))]
    out["rgf_estado"] = rgf[["exercicio", "sigla", "conta", "coluna", "valor"]]

    # 5. municípios de MS: caixa (1.1.1) no fim de cada mês por Poder/órgão, e RGF Anexo 5 (linhas de total)
    f = ((pc.field("cod_ibge") > 5000000) & (pc.field("cod_ibge") < 5100000) & (pc.field("tipo_matriz") == "MSCC")
         & (pc.field("tipo_valor") == "ending_balance") & (pc.field("classe_conta") == 1))
    mm = _ler(base, "msc_patrimonial", f, ["cod_ibge", "conta_contabil", "poder_orgao", "exercicio", "mes_referencia",
                                           "valor", "natureza_conta"])
    mm = mm[mm["conta_contabil"].astype(str).str.startswith("111")]
    mm["saldo"] = np.where(mm["natureza_conta"] == "D", mm["valor"], -mm["valor"])
    mm["poder_orgao"] = mm["poder_orgao"].astype(str)
    mm = mm.rename(columns={"exercicio": "ano", "mes_referencia": "mes"})
    out["municipios_caixa"] = mm.groupby(["cod_ibge", "ano", "mes", "poder_orgao"], as_index=False)["saldo"].sum()

    f = ((pc.field("cod_ibge") > 5000000) & (pc.field("cod_ibge") < 5100000) & (pc.field("anexo") == "RGF-Anexo 05"))
    rm = _ler(base, "rgf", f, ["exercicio", "periodo", "periodicidade", "cod_ibge", "co_poder", "conta", "coluna", "valor"])
    rm = rm[rm["conta"].str.upper().str.startswith("TOTAL")]
    # último período do ano (3º quadrimestre ou 2º semestre): é o único que traz o Anexo 5
    out["municipios_rgf"] = rm.groupby(["exercicio", "cod_ibge", "co_poder", "periodicidade", "conta", "coluna"],
                                       as_index=False)["valor"].sum()

    ent = pd.read_parquet(base / "entes.parquet")
    ent = ent[(ent["uf"] == "MS") & (ent["esfera"] == "M")].sort_values("exercicio").drop_duplicates("cod_ibge", keep="last")
    out["municipios"] = ent[["cod_ibge", "ente", "populacao", "capital"]].reset_index(drop=True)

    contagem = {}
    for nome, df in out.items():
        df = df.reset_index(drop=True)
        for c in df.select_dtypes("object").columns:
            df[c] = df[c].astype("string")
        df.to_parquet(destino / f"{nome}.parquet", index=False, compression="zstd")
        contagem[f"{nome}.parquet"] = len(df)
    meta = {"ultimo_mes_msc": f"{ult_ano}-{ult_mes:02d}", "base": "Siconfi (apidatalake.tesouro.gov.br), base local",
            "gerado_em": pd.Timestamp.now().isoformat(timespec="seconds")}
    (destino / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    if not (destino / "ms_municipios.geojson").exists():
        baixar_malha(destino)
    return contagem


def _area(anel: list) -> float:
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(anel, anel[1:]))


def _rebobinar(geom: dict) -> None:
    """Anel externo no sentido horário e furos no anti-horário, como o d3-geo (usado pelo Plotly) exige.

    A malha do IBGE segue a RFC 7946 (externo anti-horário); sem inverter, o Plotly pinta o planeta inteiro."""
    polis = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    for poli in polis:
        for k, anel in enumerate(poli):
            if (_area(anel) > 0) == (k == 0):      # externo anti-horário ou furo horário: inverte
                anel.reverse()


def baixar_malha(destino: Path = DIR) -> None:
    """Malha dos 79 municípios de MS (IBGE, API de malhas v3, qualidade mínima) para o mapa."""
    url = ("https://servicodados.ibge.gov.br/api/v3/malhas/estados/50?formato=application/vnd.geo+json"
           "&qualidade=minima&intrarregiao=municipio")
    r = requests.get(url, timeout=120, headers={"User-Agent": USER_AGENT})
    r.raise_for_status()
    geo = r.json()
    for ft in geo["features"]:
        ft["id"] = int(ft["properties"]["codarea"])
        _rebobinar(ft["geometry"])
    (destino / "ms_municipios.geojson").write_text(json.dumps(geo, separators=(",", ":")), encoding="utf-8")


# ------------------------------------------------------------------ leitura (páginas)
def carregar(pasta: Path = DIR) -> dict:
    if not (pasta / "meta.json").exists():
        return {}
    d = {p.stem: pd.read_parquet(p) for p in sorted(pasta.glob("*.parquet"))}
    d["meta"] = json.loads((pasta / "meta.json").read_text(encoding="utf-8"))
    g = pasta / "ms_municipios.geojson"
    d["geo"] = json.loads(g.read_text(encoding="utf-8")) if g.exists() else None
    return d


# ------------------------------------------------------------------ séries derivadas (só fórmulas oficiais)
def _col(df: pd.DataFrame, prefixo: str) -> pd.Series:
    return df["coluna"].str.upper().str.startswith(prefixo.upper())


def total_rgf(rgf: pd.DataFrame) -> pd.DataFrame:
    """Linha de total do Anexo 5 ('TOTAL (I…'; Executivo 2015–2016: 'Total dos Recursos')."""
    t = rgf[rgf["conta"].str.startswith("TOTAL (I") | (rgf["conta"] == "Total dos Recursos")]
    return t


def bruta_liquida(rgf: pd.DataFrame) -> pd.DataFrame:
    """Caixa bruta (a) e líquida após os RPNP do exercício, por instituição e ano (R$).

    Caixa líquida após = caixa líquida antes dos RPNP − RPNP do exercício (MDF; em 2017–2018 e no Executivo em
    2015–2016 o RGF não tinha a coluna 'após', e a conta é a mesma)."""
    t = total_rgf(rgf)
    g = lambda m: t[m].groupby(["sigla", "exercicio"])["valor"].sum()  # noqa: E731
    bruta = g(_col(t, "DISPONIBILIDADE DE CAIXA BRUTA"))
    antes = g(_col(t, "DISPONIBILIDADE DE CAIXA LÍQUIDA") & ~t["coluna"].str.upper().str.contains("APÓS"))
    rpnp = g(_col(t, "RESTOS A PAGAR EMPENHADOS E NÃO LIQUIDADOS DO EXERCÍCIO"))
    apos = g(_col(t, "DISPONIBILIDADE DE CAIXA LÍQUIDA (APÓS"))
    df = pd.DataFrame({"bruta": bruta, "antes": antes, "rpnp": rpnp, "apos_publicada": apos})
    df["rpnp"] = df["rpnp"].fillna(0)
    df["liquida"] = df["antes"] - df["rpnp"]
    return df.reset_index()


PARCELAS = {"a: caixa bruta": "DISPONIBILIDADE DE CAIXA BRUTA",
            "b: RP processados anteriores": "De Exercícios Anteriores",
            "c: RP processados do exercício": "Do Exercício",
            "d: RPNP anteriores": "Restos a Pagar Empenhados e Não Liquidados de Exercícios Anteriores",
            "e: demais obrigações": "Demais Obrigações Financeiras",
            "RPNP do exercício": "RESTOS A PAGAR EMPENHADOS E NÃO LIQUIDADOS DO EXERCÍCIO"}


def parcelas(rgf: pd.DataFrame, sigla: str, ano: int) -> dict:
    t = total_rgf(rgf)
    t = t[(t["sigla"] == sigla) & (t["exercicio"] == ano)]
    return {n: t.loc[t["coluna"].str.startswith(p), "valor"].sum() for n, p in PARCELAS.items()}


# Mapeamento oficial MSC → RGF Anexo 5 dos outros Poderes (3 últimos dígitos da fonte; Portaria STN 710/2021)
LINHAS_A5 = {"Total dos recursos não vinculados (I)": ["500", "501", "502", "503"],
             "Recursos vinculados à previdência social": ["800", "801", "802", "804"],
             "Recursos vinculados a fundos": ["759", "763"],
             "Recursos de operações de crédito": ["754"],
             "Recursos de alienação de bens/ativos": ["755", "756", "762"],
             "Recursos extraorçamentários": ["860", "861", "862", "869"],
             "Outros recursos vinculados": [str(c) for c in list(range(700, 723)) + list(range(747, 754))
                                            + [757, 758, 760, 761, 799, 898, 899]]}
FONTE_LINHA = {f: linha for linha, fontes in LINHAS_A5.items() for f in fontes}


def caixa_por_linha(cf: pd.DataFrame) -> pd.DataFrame:
    d = cf.copy()
    d["linha"] = d["fonte_recursos"].astype(str).str[1:4].map(FONTE_LINHA).fillna("fonte sem linha no mapeamento")
    d["exercicio_fonte"] = np.where(d["fonte_recursos"].astype(str).str[0] == "1", "corrente (1)", "anteriores (2)")
    return d


def movimentos_anuais(mv: pd.DataFrame) -> pd.DataFrame:
    """Duodécimos recebidos (créditos 4.5.1.1.2.02), estornos (débitos), saldo, devolução 3.5.1.1.2.09 e repasse
    concedido 3.5.1.1.2.02 por instituição e ano (R$)."""
    p = mv[mv["sigla"].isin(ORDEM)]
    g = lambda conta: p[p["conta_contabil"] == conta].groupby(["sigla", "ano"])  # noqa: E731
    a = pd.DataFrame({
        "recebido": g("451120200")["credito"].sum(),
        "estornos": g("451120200")["debito"].sum(),
        "devolucao": g("351120900")["debito"].sum() - g("351120900")["credito"].sum(),
        "concedido": g("351120200")["debito"].sum() - g("351120200")["credito"].sum(),
    }).fillna(0)
    a["saldo_vpa"] = a["recebido"] - a["estornos"]
    return a.reset_index()


def devolucoes_mensais(mv: pd.DataFrame) -> pd.DataFrame:
    """Devolução de cada Poder (3.5.1.1.2.09, débitos − créditos) e o que o Executivo recebeu (4.5.1.1.2.09,
    créditos − débitos), por mês (R$)."""
    d = mv[(mv["conta_contabil"] == "351120900") & mv["sigla"].isin(ORDEM)].copy()
    d["valor"] = d["debito"] - d["credito"]
    piv = d.pivot_table(index=["ano", "mes"], columns="sigla", values="valor", aggfunc="sum").reindex(columns=ORDEM).fillna(0)
    e = mv[(mv["conta_contabil"] == "451120900") & (mv["poder_orgao"] == "10111")]
    e = (e.groupby(["ano", "mes"])["credito"].sum() - e.groupby(["ano", "mes"])["debito"].sum())
    piv = piv[piv.abs().sum(axis=1) > 500]
    piv["soma dos Poderes"] = piv[ORDEM].sum(axis=1)
    piv["Executivo recebeu"] = e.reindex(piv.index).fillna(0)
    piv["diferença"] = piv["soma dos Poderes"] - piv["Executivo recebeu"]
    return piv.reset_index()


def rgf_municipios(rm: pd.DataFrame) -> pd.DataFrame:
    """Caixa bruta e líquida (após RPNP) por município, ano e Poder (E = Prefeitura, L = Câmara), R$.

    Linhas de total do Anexo 5: total geral (IV ou III) e não vinculados (I). O último período do ano é o único com
    o Anexo 5: 3º quadrimestre (periodicidade Q) ou 2º semestre (S, municípios com menos de 50 mil habitantes que
    optaram pela divulgação semestral, LRF art. 63)."""
    t = rm.copy()
    # um só formato por município, ano e Poder: quadrimestral (Q) se houver, senão semestral (S)
    pref = t.groupby(["cod_ibge", "exercicio", "co_poder"])["periodicidade"].transform(lambda s: "Q" if (s == "Q").any() else "S")
    t = t[t["periodicidade"] == pref]
    cu = t["conta"].str.upper()
    t["grupo"] = np.select([cu.str.startswith("TOTAL (I") | (cu == "TOTAL DOS RECURSOS"),
                            cu.str.startswith("TOTAL DOS RECURSOS NÃO VINCULADOS"),
                            cu.str.startswith("TOTAL DOS RECURSOS VINCULADOS")],
                           ["total", "nao_vinculados", "vinculados"], "")
    t = t[t["grupo"] != ""]
    colu = t["coluna"].str.upper()
    t["medida"] = np.select([colu.str.startswith("DISPONIBILIDADE DE CAIXA BRUTA"),
                             colu.str.startswith("DISPONIBILIDADE DE CAIXA LÍQUIDA") & ~colu.str.contains("APÓS"),
                             colu.str.startswith("RESTOS A PAGAR EMPENHADOS E NÃO LIQUIDADOS DO EXERCÍCIO")],
                            ["bruta", "antes", "rpnp"], "")
    t = t[t["medida"] != ""]
    p = t.pivot_table(index=["cod_ibge", "exercicio", "co_poder", "grupo"], columns="medida", values="valor",
                      aggfunc="sum").reset_index()
    for c in ("bruta", "antes", "rpnp"):
        if c not in p:
            p[c] = np.nan
    p["liquida"] = p["antes"] - p["rpnp"].fillna(0)
    return p

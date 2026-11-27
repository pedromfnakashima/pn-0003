"""Testes das páginas "Poderes de MS: caixa e devoluções" e "Municípios: disponibilidades".

1. Dados: as tabelas extraídas da base do Siconfi reproduzem valores oficiais conhecidos (devoluções conferidas com o
   parecer do TCE-MS e com o lado do Executivo; identidade DDR = caixa líquida do RGF; MSC = RGF).
2. Interface (Playwright): cada aba abre sem exceção, desenha os gráficos e é fotografada em tests/capturas/.

    pytest tests/test_caixa_poderes_e2e.py -q
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))
CAPTURAS = APP / "tests" / "capturas"

from ms_fiscal import caixa_poderes as CP  # noqa: E402
from tests.test_dashboard_e2e import _esperar, servidor  # noqa: E402,F401


@pytest.fixture(scope="module")
def dados():
    d = CP.carregar()
    if not d:
        pytest.skip("sem dados: rode python coletar.py --caixa-poderes")
    return d


def test_devolucoes_batem_com_o_executivo(dados):
    dm = CP.devolucoes_mensais(dados["movimentos"])
    assert len(dm) >= 5
    assert dm["diferença"].abs().max() < 0.01           # centavo a centavo
    # 2024: ALEMS + TCE = R$ 53.414.807,42, valor do parecer prévio do TCE-MS sobre as contas de 2024
    assert abs(dm.loc[dm["ano"] == 2024, "soma dos Poderes"].sum() - 53_414_807.42) < 0.01


def test_devolucoes_conhecidas(dados):
    an = CP.movimentos_anuais(dados["movimentos"]).set_index(["sigla", "ano"])["devolucao"] / 1e6
    assert abs(an[("ALEMS", 2023)] - 9.5) < 0.05
    assert abs(an[("ALEMS", 2024)] - 7.1) < 0.05
    assert abs(an[("ALEMS", 2025)] - 9.2) < 0.05
    assert abs(an[("TCE", 2025)] - 0.9) < 0.05
    for s in ("TJ", "MP", "DPE"):
        assert an.loc[s].abs().max() < 0.0005


def test_identidade_ddr_rgf_e_msc_rgf(dados):
    bl = CP.bruta_liquida(dados["rgf_estado"]).set_index(["sigla", "exercicio"])
    ddr = dados["ddr"].groupby(["sigla", "ano"])["saldo"].sum()
    cm = dados["caixa_mensal"]
    dez = cm[cm["mes"] == 12].groupby(["sigla", "ano"])["saldo"].sum()
    for s in ("ALEMS", "TCE", "TJ", "MP"):
        for a in (2022, 2023, 2024, 2025):
            assert abs(ddr[(s, a)] - bl.loc[(s, a), "liquida"]) < 1, (s, a)       # MCASP Parte IV 3.5.3.3
            # MSC 1.1.1 = RGF caixa bruta; TCE 2022–2024: diferenças de R$ 3,2 mil a R$ 8,5 mil (documentadas)
            tol = 10_000 if (s == "TCE" and a < 2025) else 1
            assert abs(dez[(s, a)] - bl.loc[(s, a), "bruta"]) < tol, (s, a)
    exe = dez.loc["GOV"] + dez.loc["RPPS"]
    for a in range(2020, 2026):
        assert abs(exe[a] - bl.loc[("EXEC", a), "bruta"]) < 1, a


def test_executivo_e_municipios(dados):
    bl = CP.bruta_liquida(dados["rgf_estado"]).set_index(["sigla", "exercicio"])
    assert abs(bl.loc[("EXEC", 2025), "bruta"] - 3_381_162_118.16) < 1
    assert abs(bl.loc[("EXEC", 2025), "liquida"] - 1_849_478_904.42) < 1
    mc = dados["municipios_caixa"]
    assert mc["cod_ibge"].nunique() == 79
    assert mc["ano"].min() == 2019
    rgf = CP.rgf_municipios(dados["municipios_rgf"])
    assert rgf.duplicated(["cod_ibge", "exercicio", "co_poder", "grupo"]).sum() == 0
    assert dados["geo"] is not None and len(dados["geo"]["features"]) == 79


@pytest.mark.parametrize("pagina", ["poderes-caixa", "municipios-caixa"])
def test_abas(servidor, pagina):  # noqa: F811
    from playwright.sync_api import sync_playwright

    CAPTURAS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1440, "height": 1000})
        page.goto(f"{servidor}/{pagina}", wait_until="domcontentloaded")
        _esperar(page)
        abas = page.locator('[data-baseweb="tab"]')
        n = abas.count()
        assert n >= 4
        for i in range(n):
            abas.nth(i).click()
            page.wait_for_timeout(1500)
            _esperar(page, 60_000)
            erros = page.locator('[data-testid="stException"]')
            textos = [erros.nth(k).inner_text()[:600] for k in range(erros.count())]
            assert not textos, f"Exceção em {pagina}, aba {i}: {textos}"
            painel = page.locator('[data-baseweb="tab-panel"]').nth(i)
            if not (pagina == "poderes-caixa" and i in (0, 1, 8)):   # Resumo, Entregas e Metodologia: sem gráfico
                if painel.locator(".js-plotly-plot").count() == 0 and painel.locator(".stHtml").count() == 0:
                    raise AssertionError(f"aba {i} de {pagina} sem gráfico nem tabela")
            page.screenshot(path=str(CAPTURAS / f"{pagina}-aba{i}.png"), full_page=True)
        b.close()

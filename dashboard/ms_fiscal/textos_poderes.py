"""Textos explicativos da página "Poderes de MS: caixa e devoluções".

Vêm da apresentação "Devoluções de duodécimos e saldos em conta dos Poderes de MS" (slides "Como ler e conferir"),
gerada do notebook ppn_0001/notebooks/devolucoes-saldos-poderes-ms.ipynb. As seções "O que mostra" citam os números
da análise de 27/11/2026 (MSC até out/2026, RGF até 2025); os gráficos e tabelas do painel são recalculados a cada
atualização dos dados.
"""
# flake8: noqa

TEXTOS = {'tab1': {'titulo': 'Tabela 1 – O que MS entregou ao Siconfi',
          'freq': 'Frequência: anual (cada linha é um ano; a MSC em si é mensal)',
          'secoes': [('O que é',
                      'Quanto da série existe. À esquerda: em quantos meses de cada ano as seis instituições '
                      '(Governo, ALEMS, TCE, TJ, MP e DPE) entregaram a MSC, e o primeiro e o último desses meses (1 '
                      '= janeiro, 12 = dezembro). À direita: quantas instituições entregaram o RGF do último '
                      'quadrimestre do ano, o que traz o Anexo 5 (caixa e restos a pagar).'),
                     ('De onde vêm os dados',
                      'Endpoint /extrato_entregas, um pedido por ano: '
                      'https://apidatalake.tesouro.gov.br/ords/siconfi/tt/extrato_entregas?id_ente=50&an_referencia=2025. '
                      'Cada linha da resposta é uma entrega (campo entregavel: "MSC Agregada", "Relatório de Gestão '
                      'Fiscal" etc.), com a instituição e o período.'),
                     ('Como foi calculado',
                      'Um mês entra na série só quando as seis instituições entregaram a MSC daquele mês. Para o '
                      'RGF, conta-se o número de instituições com período 3.'),
                     ('O que mostra',
                      '• MSC completa (12 meses) de 2019 a 2025 e de janeiro a outubro de 2026.\n'
                      '• A série mensal começa em jan/2019 porque a MSC de 2018 consta no extrato, mas a API a '
                      'devolve vazia (para todos os entes).\n'
                      '• RGF das seis instituições em todos os anos de 2017 a 2025; em 2015 só o do Governo (Poder '
                      'Executivo) e em 2016 o do Governo e o do MP (só Anexo 01). Por isso o caixa do Executivo '
                      'começa em 2015 e o dos Poderes em 2017. Entregar o RGF não garante o Anexo 5: em 2017 a DPE '
                      'entregou só os Anexos 01 e 06, por isso o caixa da DPE começa em 2018.\n'
                      '• 2026 ainda não tem RGF do 3º quadrimestre (sai no início de 2027).'),
                     ('Como conferir',
                      '1. Abra o endereço do extrato de 2025 acima no navegador.\n'
                      '2. Procure as linhas com entregavel = "MSC Agregada": devem existir 12 períodos para cada uma '
                      'das seis instituições.\n'
                      '3. Procure "Relatório de Gestão Fiscal" com periodo = 3: seis instituições.')]},
 'tab2': {'titulo': 'Tabela 2 – Saldo em conta de cada Poder/órgão (caixa e equivalentes de caixa, R$ mi)',
          'freq': 'Frequência: anual (posição em 31/12) e, na última linha, mensal (último mês entregue, out/2026)',
          'secoes': [('O que é',
                      'O dinheiro que cada instituição tinha em caixa e em bancos (inclusive aplicações de resgate '
                      'imediato) em 31 de dezembro de cada ano e no último mês disponível. Total = soma dos cinco.'),
                     ('De onde vêm os dados',
                      'Endpoint /msc_patrimonial, matriz mensal (MSCC), classe 1 (ativo), saldo final '
                      '(ending_balance). Conta: 1.1.1 "Caixa e equivalentes de caixa" do PCASP. Nos Poderes, quase '
                      'todo o saldo está na subconta 1.1.1.1.1.19 "Bancos conta movimento – demais contas".'),
                     ('Como foi calculado',
                      'Para cada mês e instituição (campo poder_orgao), soma-se o valor das linhas cuja '
                      'conta_contabil começa por 111: natureza D com sinal positivo, natureza C com sinal negativo. '
                      'Divide-se por 1 milhão.'),
                     ('O que mostra',
                      '• O total dos cinco passou de R$ 274,2 mi (dez/2019) para R$ 453,7 mi (dez/2025).\n'
                      '• MP é o que mais acumula (R$ 105,1 mi → R$ 211,0 mi); DPE cresce todo ano (R$ 14,7 mi → R$ '
                      '61,8 mi).\n'
                      '• ALEMS: caixa baixo; R$ 2,2 mi em 31/12/2025, o menor da série.\n'
                      '• TCE: R$ 72,0 mi em 2023 e R$ 17,9 mi em 2024, ano em que devolveu R$ 46,4 mi ao Tesouro.\n'
                      '• Out/2026: R$ 851,5 mi somados. O caixa sobe ao longo do ano e cai em dezembro (13º '
                      'salário), mas TJ (R$ 384,5 mi), MP (R$ 294,2 mi) e DPE (R$ 132,2 mi) estão nos maiores '
                      'valores da série mensal.'),
                     ('Como conferir',
                      '1. Abra: '
                      'https://apidatalake.tesouro.gov.br/ords/siconfi/tt/msc_patrimonial?id_ente=50&an_referencia=2025&me_referencia=12&co_tipo_matriz=MSCC&classe_conta=1&id_tv=ending_balance\n'
                      '2. Filtre poder_orgao = 20211 (ALEMS) e conta_contabil começando por 111.\n'
                      '3. Some valor (D positivo, C negativo). Deve dar R$ 2.234.286,20, isto é, R$ 2,2 mi (linha '
                      '2025, coluna ALEMS).\n'
                      '4. Troque me_referencia e poder_orgao para conferir as outras células.')]},
 'tab34': {'titulo': 'Tabelas 3 e 4 – Caixa bruta publicada no RGF e conferência com a MSC (R$ mi)',
           'freq': 'Frequência: anual (posição em 31/12)',
           'secoes': [('O que é',
                       'Tabela 3: a "disponibilidade de caixa bruta" em 31/12 que cada instituição publica no seu '
                       'RGF (Anexo 5). Tabela 4: a diferença entre o caixa da MSC (Tabela 2) e o do RGF. Zero = as '
                       'duas fontes oficiais batem. Vazio = falta uma delas (2017–2018 não têm MSC; a DPE não tem '
                       'Anexo 5 em 2017).'),
                      ('De onde vêm os dados',
                       'Endpoint /rgf, Anexo 05, 3º quadrimestre, um pedido por ano e por Poder (co_poder L, J, M, '
                       'D). Coluna "DISPONIBILIDADE DE CAIXA BRUTA (a)", linha TOTAL. Assembleia e TCE vêm na mesma '
                       'consulta (L), separados pelo campo instituicao.'),
                      ('Por que conferir',
                       'A MSC é enviada pelo Executivo; o RGF é elaborado e assinado por cada instituição. Se batem, '
                       'a MSC mensal pode ser usada com segurança.'),
                      ('O que mostra',
                       '• ALEMS, TJ, MP e DPE: de 2022 a 2025 as duas fontes batem centavo a centavo (TJ, MP e DPE em '
                       'todos os anos). TCE: bate em 2025; em 2022, 2023 e 2024 a MSC fica R$ 8,5 mil, R$ 3,2 mil e '
                       'R$ 3,5 mil abaixo do RGF (0,02% ou menos do saldo; causa não pública). [Correção feita no '
                       'painel em 27/11/2026: a apresentação dizia que as cinco batiam centavo a centavo.]\n'
                       '• ALEMS 2019 e 2020: a linha "Recursos ordinários" do RGF (R$ 14,2 mi e R$ 16,0 mi) é igual '
                       'à MSC; a diferença (−28,9 e −12,9) é uma linha "Outros recursos não vinculados" que a '
                       'Assembleia declarou no RGF e que não está na MSC.\n'
                       '• TCE 2019 a 2021: a MSC fica R$ 2,1 mi, R$ 4,2 mi e R$ 6,1 mi acima do RGF, na fonte '
                       'ordinária. A causa não é pública.'),
                      ('Como conferir',
                       '1. Abra: '
                       'https://apidatalake.tesouro.gov.br/ords/siconfi/tt/rgf?an_exercicio=2025&in_periodicidade=Q&nr_periodo=3&co_tipo_demonstrativo=RGF&no_anexo=RGF-Anexo%2005&co_esfera=E&co_poder=L&id_ente=50\n'
                       '2. Filtre instituicao = Assembleia Legislativa, coluna começando por "DISPONIBILIDADE DE '
                       'CAIXA BRUTA" e conta começando por "TOTAL (".\n'
                       '3. O valor deve ser 2.234.286,20 (R$ 2,2 mi), o mesmo da Tabela 2 para a ALEMS em 2025: '
                       'diferença zero na Tabela 4.')]},
 'graf1': {'titulo': 'Gráfico 1 – Saldo em conta mês a mês, jan/2019 a out/2026',
           'freq': 'Frequência: mensal (fim de cada mês; pontos = 31 de dezembro)',
           'secoes': [('O que é',
                       'A mesma conta da Tabela 2 (1.1.1, caixa e equivalentes de caixa), agora em todos os meses: '
                       '94 pontos por instituição, de jan/2019 a out/2026. Cada painel tem a sua escala, porque o TJ '
                       'e o MP têm muito mais caixa que a ALEMS e o TCE. O número no fim de cada linha é o saldo de '
                       'out/2026.'),
                      ('De onde vêm os dados',
                       'Endpoint /msc_patrimonial, MSCC, classe 1, ending_balance, um pedido por mês (me_referencia '
                       '= 1 a 12), filtrando poder_orgao e contas começadas por 111, como na Tabela 2.'),
                      ('Padrão comum',
                       'Em quase todos os anos o caixa sobe ao longo do ano e cai em dezembro ou janeiro (13º '
                       'salário e despesas de fim de ano); por isso os pontos de 31/12 ficam quase sempre abaixo dos '
                       'meses anteriores.'),
                      ('O que mostra, por instituição',
                       '• ALEMS: entre R$ 2 mi e R$ 49 mi (pico em mai/2023); desde jul/2025 fica entre R$ 2,2 mi '
                       '(dez/2025, mínimo) e R$ 13,0 mi (out/2026).\n'
                       '• TCE: de cerca de R$ 10 mi (2019) a perto de R$ 89 mi (mai/2024); cai para R$ 41,8 mi em '
                       'nov/2024 e R$ 17,9 mi em dez/2024, meses da devolução de R$ 46,4 mi.\n'
                       '• TJ: entre R$ 118 e 251 mi até 2025; em 2026 sobe quase todo mês até R$ 384,5 mi, o maior '
                       'da série (o Gráfico 3 mostra que o aumento é sobretudo em recursos de fundos).\n'
                       '• MP: crescimento quase contínuo, de R$ 105,7 mi (jan/2019) a R$ 294,2 mi.\n'
                       '• DPE: de R$ 12,7 mi (jan/2019) a R$ 132,2 mi; acelera em 2026.'),
                      ('Como conferir',
                       'Troque, no endereço da Tabela 2, an_referencia e me_referencia pelo mês desejado. Exemplo: '
                       'TCE, dez/2024 → poder_orgao 20212, an_referencia=2024, me_referencia=12: a soma das contas '
                       '111 deve dar R$ 17,9 mi.')]},
 'graf2a': {'titulo': 'Gráfico 2 (parte 1) – Caixa bruta e líquida em 31/12: ALEMS, TCE e TJ',
            'freq': 'Frequência: anual (posição em 31/12), 2017 a 2025',
            'secoes': [('O que é',
                        'Para cada ano, duas barras: a clara é a disponibilidade de caixa bruta (todo o dinheiro em '
                        'conta em 31/12); a escura é a disponibilidade de caixa líquida, o que sobra depois de '
                        'descontar o que já estava comprometido. A distância entre elas é o tamanho dos '
                        'compromissos. Barra escura abaixo de zero = insuficiência de caixa: as obrigações eram '
                        'maiores que o dinheiro.'),
                       ('A conta oficial (MDF, Tabela 5.2)',
                        'caixa líquida = a − (b + c + d + e) − RPNP do exercício, em que a = caixa bruta; b = restos '
                        'a pagar processados de anos anteriores; c = restos a pagar processados do ano; d = restos a '
                        'pagar não processados de anos anteriores; e = demais obrigações financeiras (obrigações que '
                        'não passaram pelo orçamento, como salários devidos e não empenhados, e valores de terceiros '
                        'contados no caixa); RPNP do exercício = despesas empenhadas no ano e ainda não liquidadas.'),
                       ('De onde vêm os dados',
                        'Endpoint /rgf, Anexo 05, 3º quadrimestre, linha TOTAL. Em 2017 e 2018 o RGF não tinha a '
                        'coluna "após"; foi calculada pela mesma fórmula, que o Siconfi aplica a partir de 2019 '
                        '(conferido: igual ao publicado).'),
                       ('O que mostra',
                        '• ALEMS: caixa líquida pequena todos os anos e negativa em 2017 (−R$ 9,7 mi) e 2025 (−R$ '
                        '14,5 mi). Em 2025 tinha R$ 2,2 mi em caixa e R$ 16,7 mi de obrigações (R$ 7,4 mi de RPP do '
                        'ano, R$ 6,9 mi de demais obrigações e R$ 2,4 mi de RPNP).\n'
                        '• TCE: caixa líquida de R$ 57,7 mi em 2023 e R$ 12,2 mi em 2024, depois da devolução; '
                        'levemente negativa em 2018 (−R$ 2,5 mi).\n'
                        '• TJ: compromissos altos. Em 2024, de R$ 122,5 mi em caixa, sobraram livres R$ 39,6 mi; em '
                        '2025, R$ 56,9 mi de R$ 148,0 mi. Negativo em 2017 (−R$ 13,6 mi, nos recursos vinculados).'),
                       ('Como conferir',
                        '1. Abra: '
                        'https://apidatalake.tesouro.gov.br/ords/siconfi/tt/rgf?an_exercicio=2025&in_periodicidade=Q&nr_periodo=3&co_tipo_demonstrativo=RGF&no_anexo=RGF-Anexo%2005&co_esfera=E&co_poder=L&id_ente=50\n'
                        '2. Instituição = Assembleia; conta começando por "TOTAL ("; coluna começando por '
                        '"DISPONIBILIDADE DE CAIXA LÍQUIDA (APÓS".\n'
                        '3. Deve dar −14.501.567,21 (−R$ 14,5 mi), a barra escura da ALEMS em 2025.\n'
                        '4. Para o TJ, troque co_poder=L por co_poder=J.')]},
 'graf2b': {'titulo': 'Gráfico 2 (parte 2) – Caixa bruta e líquida em 31/12: MP e DPE',
            'freq': 'Frequência: anual (posição em 31/12), 2017 a 2025',
            'secoes': [('O que é',
                        'Igual à parte 1: barra clara = caixa bruta; barra escura = caixa líquida depois dos restos '
                        'a pagar e das demais obrigações financeiras, em 31/12 de cada ano, pela fórmula oficial do '
                        'Manual de Demonstrativos Fiscais (MDF).'),
                       ('De onde vêm os dados',
                        'Endpoint /rgf, Anexo 05, 3º quadrimestre: co_poder=M para o MP e co_poder=D para a DPE. '
                        '"Sem dado" na DPE em 2017: ela não tinha Anexo 5 no Siconfi naquele ano.'),
                       ('O que mostra',
                        '• MP: é a instituição com mais dinheiro livre no fim do ano desde 2019. Em 2025, de R$ '
                        '211,0 mi em caixa, R$ 170,5 mi estavam livres de compromissos. Em 2017 e 2018 o caixa (R$ '
                        '20,2 mi e R$ 19,2 mi) era quase todo comprometido (R$ 0,1 mi livres).\n'
                        '• DPE: caixa e caixa líquida sobem quase todos os anos (a exceção da líquida é 2022): de R$ '
                        '2,1 mi (2018) para R$ 46,1 mi de caixa líquida em 2025.'),
                       ('Como conferir',
                        '1. Abra o endereço do RGF do slide anterior trocando co_poder=L por co_poder=M.\n'
                        '2. Conta "TOTAL (", coluna "DISPONIBILIDADE DE CAIXA LÍQUIDA (APÓS...".\n'
                        '3. Deve dar 170.524.425,26 (R$ 170,5 mi), a barra escura do MP em 2025.')]},
 'tab56': {'titulo': 'Tabelas 5 e 6 – Caixa líquida em 31/12 e os casos de insuficiência de caixa (R$ mi)',
           'freq': 'Frequência: anual (posição em 31/12)',
           'secoes': [('O que é',
                       'Tabela 5: os valores das barras escuras do Gráfico 2. Tabela 6: para cada caso negativo, '
                       'cada parcela da conta oficial: a = caixa bruta; b = RP processados de anos anteriores (RPP '
                       'ant.); c = RP processados do ano (RPP do ano); d = RP não processados de anos anteriores '
                       '(RPNP ant.); e = demais obrigações financeiras; RPNP do ano = RP não processados do '
                       'exercício. Caixa líquida = a − (b + c + d + e) − RPNP.'),
                      ('De onde vêm os dados',
                       'RGF Anexo 5, linha TOTAL, colunas (a), (b), (c), (d), (e), "caixa líquida antes" e "restos a '
                       'pagar empenhados e não liquidados do exercício". Para 2017–2018, caixa líquida após = antes '
                       '− RPNP do exercício (a fórmula que o Siconfi aplica de 2019 em diante; conferido: diferença '
                       'zero).'),
                      ('O que mostra',
                       '• Quatro casos de insuficiência de caixa: ALEMS 2017 (−9,7) e 2025 (−14,5), TJ 2017 (−13,6) '
                       'e TCE 2018 (−2,5).\n'
                       '• O peso maior são os restos a pagar processados do ano (despesas já liquidadas e não pagas) '
                       'e as demais obrigações financeiras.\n'
                       '• O MDF chama o negativo de "insuficiência de caixa": essas obrigações são pagas no ano '
                       'seguinte com os duodécimos que entram a partir de janeiro. Não se confundem com a dívida '
                       'consolidada (RGF Anexo 2).\n'
                       '• Exemplo, ALEMS 2025: 2,2 − 7,4 − 6,9 − 2,4 = −14,5.'),
                      ('Como conferir',
                       'No endereço do RGF (co_poder=L, 2025), instituição Assembleia, linha "TOTAL (": coluna (a) = '
                       '2.234.286,20; "Do Exercício (c)" ≈ 7,4 mi; "Demais Obrigações Financeiras (e)" ≈ 6,9 mi; '
                       'RPNP do exercício ≈ 2,4 mi; caixa líquida após = −14.501.567,21.')]},
 'tab789': {'titulo': 'Tabelas 7, 8 e 9 – Superávit financeiro em 31/12 (DDR) e duas conferências oficiais (R$ mi)',
            'freq': 'Frequência: anual (posição em 31/12); Tabela 9: só 31/12/2025',
            'secoes': [('O que é',
                        'A DDR (Disponibilidade por Destinação de Recursos, conta 8.2.1.1.1) registra, por fonte de '
                        'recursos, o dinheiro ainda livre para gastar. O MCASP (Parte IV, item 3.5.3.3) define: '
                        'ativo financeiro − passivo financeiro − empenhos a liquidar − RPNP a liquidar = DDR, e, no '
                        'fim do ano, isso é o superávit financeiro da Lei 4.320 (art. 43, § 2º). Por isso só se usa '
                        '31/12: durante o ano ela desconta empenhos do ano todo e fica negativa.'),
                       ('De onde vêm os dados',
                        'Endpoint /msc_controle, MSCC de dezembro, classe 8, ending_balance. Soma das contas '
                        'começadas por 82111, por poder_orgao; natureza C positiva, D negativa.'),
                       ('As conferências',
                        'Tabela 8: pelo MCASP, a DDR de 31/12 deve ser igual à caixa líquida do RGF (Tabela 5). '
                        'Tabela 9: a STN publica no RGF em Foco (3º quadrimestre de 2025, Tabela 12) a caixa líquida '
                        'somada dos outros Poderes de MS; como ela é montada com os mesmos RGFs, isso confere o '
                        'download.'),
                       ('O que mostra',
                        '• MP: maior superávit e crescente (R$ 78,5 mi → R$ 170,5 mi). TJ oscila (R$ 24,4 a 115,8 '
                        'mi). TCE: R$ 57,7 mi em 2023 e R$ 12,2 mi em 2024. DPE cresce (R$ 7,4 → 46,4 mi). ALEMS: '
                        'déficit em 2019, 2020 e 2025 (−R$ 14,5 mi).\n'
                        '• Tabela 8: zero para ALEMS, TCE, TJ e MP de 2022 a 2025; restam diferenças na DPE em todos '
                        'os anos (0,04 a 0,3), na ALEMS e no TCE em 2019–2021 e no TJ em 2020, de causa não '
                        'identificada.\n'
                        '• Tabela 9: bate. Em 31/12/2025 os cinco juntos tinham caixa líquida negativa nos recursos '
                        'não vinculados (−R$ 5,44 mi) e positiva nos vinculados (R$ 284,7 mi).'),
                       ('Como conferir',
                        '1. Abra: '
                        'https://apidatalake.tesouro.gov.br/ords/siconfi/tt/msc_controle?id_ente=50&an_referencia=2025&me_referencia=12&co_tipo_matriz=MSCC&classe_conta=8&id_tv=ending_balance\n'
                        '2. Filtre poder_orgao = 20211 e conta_contabil começando por 82111.\n'
                        '3. Some valor (C positivo, D negativo): −14.501.567,21, igual à caixa líquida da ALEMS no '
                        'RGF 2025.\n'
                        '4. RGF em Foco: tesourotransparente.gov.br, publicação "RGF em Foco – Estados e DF", 3º '
                        'quadrimestre de 2025.')]},
 'graf3': {'titulo': 'Gráfico 3 – Saldo em conta por vinculação de recursos (linhas do RGF Anexo 5)',
           'freq': 'Frequência: anual (posição em 31/12) e, na última barra, mensal (out/2026)',
           'secoes': [('O que é',
                       'O caixa de cada instituição (conta 1.1.1) dividido pela origem do dinheiro, agrupada '
                       'exatamente como a STN manda montar as linhas do RGF Anexo 5 dos outros Poderes (mapeamento '
                       'oficial MSC → RGF). Regra (3 últimos dígitos da fonte): não vinculados (I) = 500 a 503; '
                       'vinculados a fundos = 759 e 763; alienação de bens = 755, 756 e 762; outros vinculados = 700 '
                       'a 722, 747 a 753, 757, 758, 760 (emolumentos, taxas e custas), 761, 799, 898 e 899.'),
                      ('De onde vêm os dados',
                       'Mesma consulta da Tabela 2 (/msc_patrimonial, classe 1, saldo final), agora somando por '
                       'fonte_recursos. Começa em 2022, primeiro ano dos códigos padronizados de fonte em MS; até '
                       '2021 os códigos eram próprios do Estado e não têm mapeamento oficial.'),
                      ('Cuidado na leitura',
                       'Em 2022 MS lançou as receitas próprias dos fundos (TJ, MP, DPE e, provavelmente, TCE) nas '
                       'fontes 1501/2501, que contam como não vinculadas; de 2023 em diante, nas 759/760. A mudança '
                       'de cor entre 2022 e 2023 é de classificação, não de dinheiro.'),
                      ('O que mostra',
                       '• ALEMS: todo o caixa é não vinculado (a fonte do duodécimo).\n'
                       '• TJ, MP e DPE: de 2023 em diante a maior parte do caixa é vinculada (fundos e emolumentos). '
                       'Em 31/12/2025, os não vinculados eram R$ 30,8 mi do TJ (de R$ 148,0 mi), R$ 30,8 mi do MP '
                       '(de R$ 211,0 mi) e R$ 7,8 mi da DPE (de R$ 61,8 mi).\n'
                       '• TJ 2023 → 2024: "outros vinculados" cai de R$ 106,9 mi para R$ 9,5 mi e "fundos" sobe de '
                       'R$ 64,9 mi para R$ 80,9 mi (possível troca de fonte 760 → 759; a MSC não diz o motivo).\n'
                       '• Out/2026: TJ com R$ 277,2 mi em fundos e R$ 99,6 mi não vinculados (caixa do duodécimo '
                       'acumulado no ano, que costuma cair em dezembro).'),
                      ('Como conferir',
                       'No endereço da Tabela 2 (dez/2025), filtre poder_orgao = 30390 (TJ), conta começando por 111 '
                       'e fonte_recursos terminando em 759 ou 763 (1759, 2759...). A soma deve dar R$ '
                       '113.131.062,73, a parte roxa do TJ em 2025 (113,1).')]},
 'tab1011': {'titulo': 'Tabelas 10 e 11 – Saldo em conta por linha do RGF Anexo 5 e por exercício da fonte (R$ mi)',
             'freq': 'Frequência: anual (posição em 31/12) e, na última linha de cada instituição, mensal (out/2026)',
             'secoes': [('O que é',
                         'Tabela 10: os números do Gráfico 3, linha por linha do Anexo 5. Tabela 11: só a linha "não '
                         'vinculados (I)", separada pelo 1º dígito da fonte (Portaria STN 710/2021): 1 = recursos do '
                         'exercício corrente; 2 = recursos de exercícios anteriores, isto é, sobras de anos passados '
                         'ainda em conta.'),
                        ('De onde vêm os dados',
                         'Mesma consulta do Gráfico 3: /msc_patrimonial, MSCC, classe 1, saldo final, conta 1.1.1, '
                         'por poder_orgao e fonte_recursos (campo de 4 dígitos, por exemplo 1500, 2500, 1759).'),
                        ('Por que a Tabela 11 importa',
                         'A sobra do duodécimo de um ano passa, no ano seguinte, da fonte 1500 para a 2500. A coluna '
                         '"exercícios anteriores" é, portanto, a sobra de duodécimos antigos ainda guardada pela '
                         'instituição.'),
                        ('O que mostra',
                         '• TCE: R$ 46,5 mi de exercícios anteriores em 31/12/2023, devolvidos em nov/2024 (a coluna '
                         'cai para R$ 0,9 mi em 2024 e R$ 0,3 mi em 2025).\n'
                         '• ALEMS: R$ 9,5 mi, R$ 7,1 mi e R$ 9,2 mi de exercícios anteriores em 2022, 2023 e 2024, '
                         'que são exatamente os valores que ela devolveu no ano seguinte; zero em 2025.\n'
                         '• MP: mantém R$ 8,6 a 8,8 mi de exercícios anteriores desde 2023, sem devolver.\n'
                         '• TJ e DPE: zeraram esse saldo.\n'
                         '• Em 2022, TJ, MP e DPE têm valores altos em "anteriores" porque as receitas próprias dos '
                         'fundos estavam lançadas na fonte 2501 (ver o Gráfico 3).'),
                        ('Como conferir',
                         'No endereço da MSC de dez/2023 (an_referencia=2023), filtre poder_orgao = 20212 (TCE), '
                         'conta começando por 111 e fonte_recursos = 2500: a soma deve dar cerca de R$ 46,5 mi.')]},
 'tab12': {'titulo': 'Tabela 12 – Devoluções ao Tesouro, mês a mês, conferidas com o Executivo (R$ mi)',
           'freq': 'Frequência: mensal (só os meses com lançamento)',
           'secoes': [('O que é',
                       'Cada linha é um mês em que algum Poder/órgão lançou uma devolução ao Tesouro Estadual. '
                       'Colunas ALEMS a DPE: valor devolvido por cada um. "Soma dos Poderes": total. "Executivo '
                       'recebeu": o que o Governo do Estado registrou como devolução recebida no mesmo mês. '
                       '"Diferença": soma menos Executivo (zero = os dois lados batem).'),
                      ('De onde vêm os dados',
                       'Endpoint /msc_patrimonial, MSCC, movimento do mês (period_change). Lado do Poder: classe 3, '
                       'conta 3.5.1.1.2.09 "Devolução de transferências recebidas" (na API, 351120900), débitos '
                       'menos créditos. Lado do Executivo: classe 4, conta 4.5.1.1.2.09 "Devolução de transferências '
                       'concedidas" (451120900), poder_orgao 10111, créditos menos débitos.'),
                      ('Por que é devolução',
                       'Os nomes oficiais das contas no PCASP, a conferência dos dois lados no mesmo mês e o parecer '
                       'prévio do TCE-MS sobre as contas de 2024, que cita a conta "4.5.1.1.2.09.01 – devolução de '
                       'duodécimo concedido" com saldo de R$ 53.414.807,42.'),
                      ('O que mostra',
                       '• Cinco devoluções em toda a série: ALEMS em jan/2023 (R$ 9,5 mi), mar/2024 (R$ 7,1 mi) e '
                       'jul/2025 (R$ 9,2 mi); TCE em nov/2024 (R$ 46,4 mi) e dez/2025 (R$ 0,9 mi).\n'
                       '• Diferença zero em todos os meses e nenhum mês em que o Executivo registre devolução sem o '
                       'lançamento de um Poder.\n'
                       '• O total de 2024 (R$ 7.052.516,00 + R$ 46.362.291,42 = R$ 53.414.807,42) é igual ao do '
                       'parecer do TCE-MS (que escreve R$ 43.362.291,42 para o TCE; a conta dele só fecha com R$ '
                       '46.362.291,42, o valor da MSC).\n'
                       '• Não há mês fixo: janeiro, março, julho, novembro e dezembro.'),
                      ('Como conferir',
                       '1. Abra: '
                       'https://apidatalake.tesouro.gov.br/ords/siconfi/tt/msc_patrimonial?id_ente=50&an_referencia=2025&me_referencia=7&co_tipo_matriz=MSCC&classe_conta=3&id_tv=period_change\n'
                       '2. Filtre poder_orgao = 20211 e conta_contabil = 351120900: débito de 9.214.034,47 (R$ 9,2 '
                       'mi, jul/2025).\n'
                       '3. Abra o mesmo endereço com classe_conta=4 e filtre poder_orgao = 10111 e conta 451120900: '
                       'crédito de 9.214.034,47.\n'
                       '4. TCE, nov/2024: débito 47.652.211,22 e crédito (estorno parcial) 1.289.919,80 → '
                       '46.362.291,42.')]},
 'tab1315': {'titulo': 'Tabelas 13, 14 e 15 – Duodécimos recebidos e devolvidos por ano: ALEMS, TCE e TJ (R$ mi)',
             'freq': 'Frequência: anual (soma dos movimentos mensais; 2026 só até outubro)',
             'secoes': [('O que é cada coluna',
                         '• Créditos 4.5.1.1.2.02: o duodécimo recebido no ano (conta "Repasse recebido").\n'
                         '• Débitos 4.5.1.1.2.02: estornos dessa conta (lançamentos que anulam repasses; ver as '
                         'Tabelas 18 e 19).\n'
                         '• Saldo em 31/12: créditos menos débitos, igual ao saldo final da conta na MSC de dezembro '
                         '(as contas de VPA começam o ano zeradas).\n'
                         '• Devolução 3.5.1.1.2.09: o devolvido ao Tesouro (Tabela 12).\n'
                         '• Repasse concedido 3.5.1.1.2.02: repasses que o próprio Poder fez a outro órgão; o '
                         'destino não é identificável, por isso não é somado à devolução.'),
                        ('De onde vêm os dados',
                         'Endpoint /msc_patrimonial, MSCC, period_change, classes 3 e 4, todos os meses do ano, '
                         'somados.'),
                        ('O que mostra',
                         '• Duodécimo recebido de 2019 a 2025: ALEMS de R$ 269,1 mi para R$ 502,9 mi; TCE de R$ '
                         '268,9 mi para R$ 426,8 mi; TJ de R$ 849,1 mi para R$ 1.415,0 mi.\n'
                         '• Estornos altos em 2023: TJ R$ 86,8 mi e TCE R$ 29,4 mi, vindos de lançamentos quase '
                         'iguais em junho e agosto (Tabela 18). Com eles, o saldo do TJ em 2023 (R$ 1.166,3 mi) fica '
                         'a R$ 0,6 mi do limite da LOA de 2023 (R$ 1.165,7 mi).\n'
                         '• Devolução: ALEMS em 2023, 2024 e 2025; TCE em 2024 e 2025; TJ nenhuma.\n'
                         '• ALEMS 2019: estornos de R$ 13,7 mi, dos quais R$ 12,3 mi em janeiro (a devolução em '
                         'dinheiro de jan/2019; slide do Gráfico 4).'),
                        ('Como conferir',
                         '1. Abra, para cada mês de 2025, '
                         'https://apidatalake.tesouro.gov.br/ords/siconfi/tt/msc_patrimonial?id_ente=50&an_referencia=2025&me_referencia=M&co_tipo_matriz=MSCC&classe_conta=4&id_tv=period_change '
                         '(M = 1 a 12).\n'
                         '2. Filtre poder_orgao = 20211 e conta 451120200; some os créditos (C) e os débitos (D) dos '
                         '12 meses.\n'
                         '3. Deve dar créditos 505.056.904,96 e débitos 2.167.691,39: saldo R$ 502,9 mi.')]},
 'tab1617': {'titulo': 'Tabelas 16 e 17 – Duodécimos recebidos e devolvidos por ano: MP e DPE (R$ mi)',
             'freq': 'Frequência: anual (soma dos movimentos mensais; 2026 só até outubro)',
             'secoes': [('O que é',
                         'As mesmas colunas do slide anterior, para o MP e a DPE: duodécimo recebido (créditos e '
                         'débitos da conta 4.5.1.1.2.02 e saldo em 31/12), devolução (3.5.1.1.2.09) e repasse '
                         'concedido (3.5.1.1.2.02).'),
                        ('De onde vêm os dados',
                         'Endpoint /msc_patrimonial, MSCC, period_change, classes 3 e 4, poder_orgao 50511 (MP) e '
                         '60611 (DPE), somando os meses do ano.'),
                        ('O que mostra',
                         '• Duodécimo recebido de 2019 a 2025: MP de R$ 422,2 mi para R$ 752,8 mi; DPE de R$ 199,8 '
                         'mi para R$ 359,5 mi.\n'
                         '• Nenhuma devolução na conta própria em nenhum ano.\n'
                         '• Estornos: MP R$ 45,1 mi em 2023 (pares de junho e agosto); DPE R$ 23,8 mi em 2023, R$ '
                         '29,3 mi em 2024 e R$ 14,6 mi em 2025.\n'
                         '• Repasse concedido: DPE R$ 8,9 mi em 2023 (R$ 8,0 mi em set/2023); MP até R$ 1,6 mi. O '
                         'destino não é identificável.'),
                        ('Como conferir',
                         'Mesmo procedimento do slide anterior, com poder_orgao = 50511 ou 60611. Exemplo: DPE, '
                         'set/2023, classe_conta=3, conta 351120200: débito de 8.000.000,00.')]},
 'tab18': {'titulo': 'Tabela 18 – Estornos do duodécimo recebido acima de R$ 1 mi: ALEMS, TCE e TJ (R$ mi)',
           'freq': 'Frequência: mensal (só os meses com débitos acima de R$ 1 milhão)',
           'secoes': [('O que é',
                       'Os meses em que a instituição teve mais de R$ 1 mi de débitos (estornos) na conta do '
                       'duodécimo recebido (4.5.1.1.2.02), ao lado dos créditos do mesmo mês. Um estorno pode ser a '
                       'correção de um lançamento (por exemplo, um repasse lançado a mais) ou uma devolução '
                       'registrada como estorno. A MSC não informa o motivo; por isso a tabela não classifica os '
                       'casos.'),
                      ('De onde vêm os dados',
                       'Endpoint /msc_patrimonial, MSCC, classe 4, period_change, conta 451120200: a linha D é o '
                       'débito do mês; a linha C, o crédito.'),
                      ('O que mostra',
                       '• Junho e agosto de 2023: TJ (R$ 42,9 mi e 42,9 mi) e TCE (13,6 e 13,3) têm débitos quase '
                       'iguais nos dois meses, com créditos acima dos meses vizinhos (TJ: R$ 142,6 e 139,3 mi); MP e '
                       'DPE repetem o padrão (slide seguinte). Lançamento comum a quatro instituições, lançado e '
                       'estornado.\n'
                       '• Março de 2026: TCE (13,5), TJ (12,6) e MP (7,2) no mesmo mês, de novo um padrão comum.\n'
                       '• ALEMS, jan/2019: R$ 12,3 mi. Os R$ 11 mi devolvidos em 22/01/2019 na governadoria (SES-MS '
                       'e Capital News) não aparecem como devolução: não há despesa da ALEMS de valor parecido em '
                       'jan a mar/2019; em mar/2019 entram R$ 11.006.849,35 numa conta bancária do Executivo e o '
                       'caixa da ALEMS cai cerca de R$ 11 mi. A devolução existiu, mas foi lançada como estorno.'),
                      ('Como conferir',
                       'https://apidatalake.tesouro.gov.br/ords/siconfi/tt/msc_patrimonial?id_ente=50&an_referencia=2019&me_referencia=1&co_tipo_matriz=MSCC&classe_conta=4&id_tv=period_change '
                       '→ poder_orgao 20211, conta 451120200, natureza D: 12.300.000,00.')]},
 'tab19': {'titulo': 'Tabela 19 – Estornos do duodécimo recebido acima de R$ 1 mi: MP e DPE (R$ mi)',
           'freq': 'Frequência: mensal (só os meses com débitos acima de R$ 1 milhão)',
           'secoes': [('O que é',
                       'A continuação da Tabela 18, para o MP e a DPE: meses com mais de R$ 1 mi de débitos na conta '
                       'do duodécimo recebido (4.5.1.1.2.02) e os créditos do mesmo mês. Sem classificação: a MSC '
                       'não diz se é correção ou devolução.'),
                      ('De onde vêm os dados',
                       'Endpoint /msc_patrimonial, MSCC, classe 4, period_change, conta 451120200, poder_orgao 50511 '
                       '(MP) e 60611 (DPE).'),
                      ('O que mostra',
                       '• MP e DPE repetem o padrão de junho e agosto de 2023 (MP R$ 22,3 e 22,3 mi; DPE R$ 11,9 e '
                       '11,8 mi), o mesmo do TJ e do TCE.\n'
                       '• MP também em mar/2026 (R$ 7,2 mi), junto com TCE e TJ.\n'
                       '• DPE: estornos altos em out/2024 (R$ 29,1 mi, com R$ 55,8 mi de créditos) e abr/2025 (R$ '
                       '14,2 mi, com R$ 41,9 mi de créditos), sem notícia ou documento que os explique.\n'
                       '• Nenhum estorno é somado às devoluções.'),
                      ('Como conferir',
                       'https://apidatalake.tesouro.gov.br/ords/siconfi/tt/msc_patrimonial?id_ente=50&an_referencia=2024&me_referencia=10&co_tipo_matriz=MSCC&classe_conta=4&id_tv=period_change '
                       '→ poder_orgao 60611, conta 451120200: natureza D ≈ 29,1 mi e natureza C ≈ 55,8 mi.')]},
 'tab20': {'titulo': 'Tabela 20 – Uso, por MS, das contas de devolução de duodécimo criadas pela STN em 2023',
           'freq': 'Frequência: anual',
           'secoes': [('O que é',
                       'Depois da Emenda Constitucional 109/2021, a STN criou contas específicas para a devolução de '
                       'duodécimos: um passivo "saldos de duodécimos a devolver" no Poder e uma receita patrimonial '
                       '"devolução de repasse concedido" no Executivo, com o roteiro de lançamentos da Nota Técnica '
                       'SEI 57145/2022/ME (§ 60). A tabela verifica se MS usa essas contas.'),
                      ('De onde vêm os dados',
                       'Endpoint /msc_patrimonial: classe 2 (saldo final) para o passivo 218920107; classes 3 e 4 '
                       '(movimento) para 3512201xx, 451220207 e 451220104.'),
                      ('O que mostra',
                       '• Tabela vazia: MS não usa as contas específicas da STN. O Estado registra a devolução '
                       'diretamente nas contas 3.5.1.1.2.09 (Poder) e 4.5.1.1.2.09 (Executivo), no mês do pagamento, '
                       'sem passar por um passivo "a devolver".\n'
                       '• O uso é escolha de cada ente: na mesma base, 18 municípios de MS usam a receita '
                       'patrimonial da STN em 2025 e 27 em 2026; o Estado de Mato Grosso também usa.\n'
                       '• Consequência: em MS, quem procura a devolução nas contas da STN encontra zero; é preciso '
                       'olhar a 3.5.1.1.2.09.'),
                      ('Como conferir',
                       'Abra o endereço da MSC de dez/2025 com classe_conta=2 e procure conta_contabil = 218920107 '
                       'com poder_orgao 20211 a 60611: nenhuma linha. Com classe_conta=4, procure 451220207 ou '
                       '451220104 com poder_orgao 10111: nenhuma linha.')]},
 'graf4': {'titulo': 'Gráfico 4 – Devoluções de duodécimos ao Tesouro Estadual por ano (conta 3.5.1.1.2.09)',
           'freq': 'Frequência: anual (soma dos meses); 2026 só até outubro',
           'secoes': [('O que é',
                       'Cada barra é o total devolvido no ano pela instituição, somando os meses da Tabela 12. Zero '
                       'quer dizer que não houve lançamento nessa conta naquele ano, o que tem três explicações '
                       'diferentes.'),
                      ('1. 2019 a 2022 (faixa cinza): MS ainda não usava esta conta',
                       'A Nota Técnica SEI 57145/2022 da STN, de 27/12/2022, mandou registrar a devolução "em conta '
                       'com código e descrição diferentes do repasse ordinário" (§ 60); a primeira devolução de MS '
                       'nessa conta é de jan/2023. Antes:\n'
                       '• 2015 a 2017: a "devolução" da ALEMS (mais de R$ 80 mi, R$ 2 a 3 mi por mês) era repasse a '
                       'menor. O presidente da Assembleia: "Chamamos de devolução, mas na verdade deixamos de '
                       'receber estes valores" (Campo Grande News, 31/12/2017). Não gera lançamento; só um duodécimo '
                       'abaixo da LOA (em 2018: R$ 243,0 mi de jan a nov para uma LOA de R$ 290 mi; em 2022: R$ 28,8 '
                       'mi abaixo da dotação).\n'
                       '• Jan/2019: R$ 11 mi devolvidos em dinheiro, lançados como estorno (Tabela 18), fora desta '
                       'conta.'),
                      ('2. TCE em 2023: houve superávit, mas não houve devolução',
                       'O TCE tinha R$ 24,5 mi de superávit de duodécimos em 31/12/2022 e não devolveu nada em 2023 '
                       '(Gráfico 5).'),
                      ('3. 2026 (até outubro): ainda não houve devolução',
                       'A ALEMS fechou 2025 com déficit de R$ 14,5 mi na fonte do duodécimo (nada a devolver); o TCE '
                       'tinha só R$ 0,3 mi de superávit. As devoluções ocorreram em meses variados, então ainda pode '
                       'surgir alguma até dezembro.'),
                      ('TJ, MP e DPE',
                       'Nenhum lançamento nesta conta de 2019 a 2026. Isso não prova que nunca devolveram: uma sobra '
                       'descontada das parcelas do ano seguinte (Constituição, art. 168, § 2º) não aparece como '
                       'devolução, e o TCE-MS diz, no parecer sobre as contas de 2024, que não conseguiu verificar '
                       'essas deduções para os demais Poderes.'),
                      ('Siglas e códigos não explicam os zeros',
                       'ALMS e ALEMS são a mesma Assembleia, com um único código (20211); a mudança dos códigos de '
                       'fonte em 2022 afeta só a análise por fonte.'),
                      ('Como conferir', 'Some os valores mensais da Tabela 12 por ano e instituição.')]},
 'graf5': {'titulo': 'Gráfico 5 – Superávit de duodécimos em 31/12 e devolução no ano seguinte',
           'freq': 'Frequência: anual (superávit em 31/12 do ano anterior; devolução = soma dos meses do ano)',
           'secoes': [('O que é',
                       'Para cada instituição e ano da devolução: a barra clara é o superávit de duodécimos que ela '
                       'tinha em 31/12 do ano anterior; a escura é a devolução lançada no ano. Barras iguais = '
                       'devolveu exatamente o superávit apurado. Clara sem escura = superávit não devolvido na conta '
                       'própria. Abaixo de zero = déficit nessa fonte.'),
                      ('Fundamento',
                       'A Constituição (art. 168, § 2º) manda restituir o "saldo financeiro" dos duodécimos. A NT '
                       '57145/2022 (§§ 32 a 37) define esse saldo como a sobra depois dos restos a pagar e diz que, '
                       'mantida a fonte original, é possível apurá-lo pela fonte de recursos nas contas de DDR. Em '
                       'MS, o dinheiro do duodécimo fica na fonte 1500 (observação dos dados, não regra da NT); a '
                       'sobra de anos anteriores, na 2500.'),
                      ('De onde vêm os dados',
                       'Barra clara: /msc_controle, MSCC de dezembro, classe 8, contas 82111, fontes 1500 e 2500. '
                       'Barra escura: Tabela 12 (conta 3.5.1.1.2.09).'),
                      ('O que mostra',
                       '• ALEMS: devolução igual, centavo a centavo, ao superávit do ano anterior (R$ 9,5 mi, R$ 7,1 '
                       'mi e R$ 9,2 mi). Em 31/12/2025 tinha déficit de R$ 14,5 mi nessa fonte: nada a devolver em '
                       '2026.\n'
                       '• TCE: em 2024 devolveu R$ 46,4 mi de R$ 46,5 mi; em 2025, exatamente o superávit (R$ 0,9 '
                       'mi). Não devolveu os R$ 24,5 mi de 2022.\n'
                       '• TJ: superávit de R$ 0,2 mi nessa fonte de 2022 a 2024, nunca devolvido.\n'
                       '• MP: R$ 8,6 a 8,8 mi de superávit desde 2022, sem devolução registrada.\n'
                       '• DPE: superávit nulo ou negativo (−R$ 2,4 mi em 31/12/2022).\n'
                       '• Conclusão: quem devolve devolve exatamente o superávit apurado; o do MP e o do TCE de 2022 '
                       'não aparecem devolvidos (podem ter sido descontados das parcelas).'),
                      ('Como conferir',
                       '1. Abra: '
                       'https://apidatalake.tesouro.gov.br/ords/siconfi/tt/msc_controle?id_ente=50&an_referencia=2024&me_referencia=12&co_tipo_matriz=MSCC&classe_conta=8&id_tv=ending_balance\n'
                       '2. Filtre poder_orgao = 20211, conta começando por 82111 e fonte 1500 ou 2500: soma '
                       '9.214.034,47.\n'
                       '3. Compare com a devolução de jul/2025 (Tabela 12): 9.214.034,47.')]},
 'tab21': {'titulo': 'Tabela 21 – Superávit de duodécimos (DDR, fonte 500) e devolução no ano seguinte (R$ mi)',
           'freq': 'Frequência: anual (superávit = posição em 31/12 do ano anterior; devolução = soma dos meses do '
                   'ano)',
           'secoes': [('O que é',
                       'Os números do Gráfico 5. Coluna 1: saldo da DDR 8.2.1.1.1 nas fontes 1500 e 2500 da '
                       'instituição em 31/12 do ano anterior ao indicado na linha (por exemplo, a linha "ALEMS 2025" '
                       'traz o superávit de 31/12/2024). Coluna 2: devolução lançada no ano da linha (conta '
                       '3.5.1.1.2.09). Valor negativo na coluna 1 = déficit financeiro nessa fonte.'),
                      ('De onde vêm os dados',
                       'Coluna 1: /msc_controle, MSCC de dezembro, classe 8, ending_balance, contas começadas por '
                       '82111, natureza C positiva. Coluna 2: /msc_patrimonial, classe 3, period_change, conta '
                       '351120900, somada no ano.'),
                      ('O que mostra',
                       '• Linhas iguais: ALEMS 2023, 2024 e 2025; TCE 2025. TCE 2024 quase igual (46,4 de 46,5).\n'
                       '• Superávit sem devolução: TCE 2023 (24,5); MP em todos os anos (8,6 a 8,8); TJ 2023 a 2025 '
                       '(0,2).\n'
                       '• Déficit: ALEMS 2026 (−14,5), DPE 2023 (−2,4) e valores próximos de zero da DPE nos demais '
                       'anos.'),
                      ('Como conferir',
                       'Use os endereços do slide anterior: a DDR de dez/2024 da ALEMS (fontes 1500 e 2500) deve '
                       'somar 9.214.034,47, igual à devolução de jul/2025 (Tabela 12).')]},
 'graf6': {'titulo': 'Gráfico 6 – Disponibilidade de caixa do Poder Executivo de MS',
           'freq': 'Frequência: mensal (esquerda, jan/2019 a out/2026) e anual em 31/12 (direita, 2015 a 2025)',
           'secoes': [('O que é',
                       'O mesmo tratamento dado aos Poderes e órgãos nos Gráficos 1 e 2, agora para o Poder '
                       'Executivo (o Governo do Estado, que arrecada os tributos e repassa os duodécimos). À '
                       'esquerda, como no Gráfico 1: o dinheiro em caixa e bancos no fim de cada mês. À direita, '
                       'como no Gráfico 2: caixa bruta (barra clara) e caixa líquida depois dos restos a pagar e das '
                       'demais obrigações (barra escura) em 31/12. Escala em bilhões de reais.'),
                      ('De onde vêm os dados',
                       'Esquerda: /msc_patrimonial, MSCC, classe 1, ending_balance, contas começadas por 111, '
                       'poder_orgao 10111 (Governo Estadual: administração direta e indireta) e 10112 (RPPS '
                       'Estadual, previdência dos servidores, AGEPREV). Direita: /rgf, Anexo 05, 3º quadrimestre, '
                       'co_poder=E, linha do total (que inclui o RPPS). O Siconfi tem o Anexo 5 do Executivo desde '
                       '2015, dois anos antes dos outros Poderes.'),
                      ('Detalhe de cálculo',
                       'Caixa líquida após = caixa líquida antes − restos a pagar não processados do ano (fórmula do '
                       'MDF; igual à coluna publicada em todos os anos em que ela existe). Em 2015 e 2016 o RGF '
                       'usava outro modelo (linha "Total dos Recursos"); em 2015 o Siconfi tem os dois modelos com '
                       'os mesmos valores e só um é usado.'),
                      ('O que mostra',
                       '• Em 31/12/2025 o Executivo tinha R$ 3,38 bi em caixa, cerca de 7 vezes os R$ 453,7 mi dos '
                       'cinco Poderes e órgãos somados.\n'
                       '• Mês a mês: de R$ 1,25 bi (fev/2019, mínimo) a R$ 6,13 bi (mai/2022, máximo); depois cai, '
                       'para R$ 3,28 bi em out/2026. Desde 2025 oscila entre R$ 2,77 bi (out/2025) e R$ 4,34 bi '
                       '(mar/2026).\n'
                       '• RPPS: caixa pequeno (R$ 15,6 mi em 31/12/2025) porque os recursos da previdência ficam '
                       'aplicados em investimentos (conta 1.1.4, R$ 248,9 mi), que não contam como caixa.\n'
                       '• Caixa líquida negativa (insuficiência de caixa) em 2017 (−R$ 0,87 bi), 2018 (−R$ 0,20 bi) '
                       'e 2019 (−R$ 0,19 bi); positiva desde 2020, com pico de R$ 3,59 bi em 2021 e R$ 1,85 bi em '
                       '2025.'),
                      ('Como conferir',
                       '1. Abra: '
                       'https://apidatalake.tesouro.gov.br/ords/siconfi/tt/msc_patrimonial?id_ente=50&an_referencia=2025&me_referencia=12&co_tipo_matriz=MSCC&classe_conta=1&id_tv=ending_balance\n'
                       '2. Filtre poder_orgao 10111 e 10112 e conta começando por 111; some (D positivo, C '
                       'negativo): R$ 3,38 bi.\n'
                       '3. Abra o endereço do RGF trocando co_poder=L por co_poder=E: coluna "DISPONIBILIDADE DE '
                       'CAIXA BRUTA", linha "TOTAL (IV)": o mesmo valor.')]},
 'tab22': {'titulo': 'Tabela 22 – Disponibilidade de caixa do Poder Executivo: MSC e RGF (R$ bilhões)',
           'freq': 'Frequência: anual (posição em 31/12) e, na última linha, mensal (último mês entregue, out/2026)',
           'secoes': [('O que é cada coluna',
                       '• MSC: Governo (10111) e MSC: RPPS (10112): saldo da conta 1.1.1 (caixa e equivalentes de '
                       'caixa) de cada código de Poder/órgão do Executivo.\n'
                       '• MSC: total: a soma dos dois.\n'
                       '• RGF: caixa bruta: "disponibilidade de caixa bruta (a)", linha do total, do RGF Anexo 5 do '
                       'Executivo.\n'
                       '• RGF: caixa líquida: depois dos restos a pagar e das demais obrigações financeiras.\n'
                       '• MSC − RGF: diferença entre as duas fontes (zero = batem).\n'
                       '• Vazio (–): a fonte não tem o dado (MSC só desde 2019; RGF só até 2025).'),
                      ('De onde vêm os dados',
                       'As mesmas consultas do Gráfico 6: /msc_patrimonial (classe 1, saldo final, dezembro de cada '
                       'ano e out/2026) e /rgf (Anexo 05, co_poder=E).'),
                      ('O que mostra',
                       '• De 2020 a 2025 a MSC (10111 + 10112) é exatamente a caixa bruta do RGF do Executivo; em '
                       '2019 fica R$ 0,01 bi abaixo (R$ 14,7 mi), diferença de causa não pública.\n'
                       '• O RGF do Executivo inclui o RPPS: por isso a conferência soma os dois códigos.\n'
                       '• O caixa bruto triplicou de 2019 (R$ 1,52 bi) para 2021 (R$ 5,08 bi) e voltou a R$ 3,38 bi '
                       'em 2025.\n'
                       '• A caixa líquida foi negativa de 2017 a 2019 e positiva desde 2020.\n'
                       '• 2015 a 2018 têm só o RGF; out/2026 tem só a MSC.'),
                      ('Como conferir',
                       'Linha 2025: no endereço da MSC de dez/2025, some as contas 111 dos códigos 10111 (R$ 3,37 '
                       'bi) e 10112 (R$ 0,02 bi); no RGF de 2025 com co_poder=E, a caixa bruta da linha "TOTAL (IV)" '
                       'deve ser R$ 3,38 bi e a caixa líquida "após", R$ 1,85 bi.')]},
 'perguntas': {'titulo': 'As duas perguntas e as respostas curtas',
               'freq': '',
               'secoes': [('1. É possível saber quanto cada Poder/órgão devolveu de duodécimo ao Tesouro?',
                           '• Duodécimo: a parcela mensal do orçamento que o Governo do Estado entrega à ALEMS, ao '
                           'TCE, ao TJ, ao MP e à DPE (Constituição, art. 168).\n'
                           '• Sim, de 2023 em diante, com valor e mês exatos. MS registra a devolução numa conta '
                           'própria (3.5.1.1.2.09) do Poder que devolve e noutra (4.5.1.1.2.09) do Executivo que '
                           'recebe; os dois lados batem centavo a centavo.\n'
                           '• Foram cinco devoluções: ALEMS em jan/2023 (R$ 9,5 mi), mar/2024 (R$ 7,1 mi) e jul/2025 '
                           '(R$ 9,2 mi); TCE em nov/2024 (R$ 46,4 mi) e dez/2025 (R$ 0,9 mi). TJ, MP e DPE não têm '
                           'lançamento nessa conta.\n'
                           '• Antes de 2023 não dá para medir com segurança: a "devolução" era em geral um repasse a '
                           'menor (não gera lançamento), e a devolução em dinheiro de jan/2019 foi lançada como '
                           'estorno.'),
                          ('2. É possível saber quanto dinheiro cada um tem em conta?',
                           '• Sim. Mês a mês, de jan/2019 a out/2026, pela Matriz de Saldos Contábeis (MSC, conta '
                           '1.1.1 "caixa e equivalentes de caixa"), por fonte de recursos.\n'
                           '• Em 31 de dezembro, de 2017 a 2025, pelo Relatório de Gestão Fiscal (RGF, Anexo 5) que '
                           'cada instituição publica, que também mostra quanto desse dinheiro já estava '
                           'comprometido.\n'
                           '• De 2022 a 2025 as duas fontes batem centavo a centavo, salvo o TCE em 2022–2024 (diferenças '
                           'de R$ 3 mil a R$ 9 mil).\n'
                           '• Nenhuma fonte pública informa banco, agência ou número de conta: o "saldo em conta" é '
                           'o total contábil de cada instituição.'),
                          ('Regra deste trabalho',
                           'Só se usam variáveis e agregações oficiais (contas do Plano de Contas, linhas do RGF, '
                           'conceitos do Manual de Contabilidade do Tesouro). Nenhum indicador foi criado.')]},
 'fontes': {'titulo': 'De onde vêm os dados e como qualquer pessoa pode conferi-los',
            'freq': '',
            'secoes': [('A fonte: a API de dados abertos do Siconfi',
                        '• Siconfi: sistema do Tesouro Nacional (STN) que recebe a contabilidade de União, Estados e '
                        'municípios.\n'
                        '• Endereço: https://apidatalake.tesouro.gov.br/ords/siconfi/tt/ (sem login; limite de 1 '
                        'consulta por segundo; resposta em JSON, até 5.000 linhas por página).\n'
                        '• Documentação oficial: apidatalake.tesouro.gov.br/docs/siconfi\n'
                        '• MS tem o código IBGE 50 (parâmetro id_ente=50).'),
                       ('Os três endpoints usados',
                        '• /msc_patrimonial: Matriz de Saldos Contábeis (MSC), contas de ativo, passivo e variações '
                        'patrimoniais, mês a mês.\n'
                        '• /msc_controle: MSC, contas de controle (inclui a DDR, disponibilidade por destinação de '
                        'recursos).\n'
                        '• /rgf: Relatório de Gestão Fiscal de cada Poder (parâmetro co_poder: L = Assembleia e TCE, '
                        'J = TJ, M = MP, D = DPE).'),
                       ('Como separar cada instituição na MSC',
                        'Cada linha da MSC tem o campo poder_orgao: 20211 = ALEMS; 20212 = TCE; 30390 = TJ; 50511 = '
                        'MP; 60611 = DPE; 10111 = Poder Executivo.\n'
                        'O campo natureza_conta diz se o valor é devedor (D) ou credor (C). Contas de ativo e de '
                        'despesa patrimonial (VPD): D positivo. Contas de receita patrimonial (VPA) e de controle 8: '
                        'C positivo.'),
                       ('Tipos de valor',
                        '• ending_balance: saldo no último dia do mês.\n'
                        '• period_change: movimento do mês, em duas linhas (total dos débitos e total dos '
                        'créditos).'),
                       ('Como conferir qualquer número deste material',
                        'Cada slide de explicação traz a consulta exata (endereço da API), o filtro a aplicar e o '
                        'valor que deve aparecer. Basta colar o endereço no navegador ou numa planilha que leia '
                        'JSON.')]},
 'glossario': {'titulo': 'Glossário: termos e siglas usados em todo o material',
               'freq': '',
               'secoes': [('Instituições e normas',
                           '• ALEMS: Assembleia Legislativa; TCE: Tribunal de Contas do Estado; TJ: Tribunal de '
                           'Justiça; MP: Ministério Público; DPE: Defensoria Pública.\n'
                           '• STN: Secretaria do Tesouro Nacional. LOA: Lei Orçamentária Anual. LRF: Lei de '
                           'Responsabilidade Fiscal.\n'
                           '• PCASP: Plano de Contas Aplicado ao Setor Público (lista oficial de contas; '
                           '1.1.1.1.1.19 aparece na API como 111111900).\n'
                           '• MCASP: Manual de Contabilidade Aplicada ao Setor Público. MDF: Manual de '
                           'Demonstrativos Fiscais.\n'
                           '• NT 57145/2022: Nota Técnica da STN sobre duodécimos (27/12/2022).'),
                          ('Relatórios',
                           '• MSC: Matriz de Saldos Contábeis, enviada todo mês pelo Estado; MSCC é a matriz '
                           'mensal.\n'
                           '• RGF: Relatório de Gestão Fiscal; o Anexo 5 (só no fim do ano) mostra o caixa e os '
                           'restos a pagar.'),
                          ('Conceitos contábeis',
                           '• Disponibilidade de caixa bruta: todo o dinheiro em caixa, bancos e aplicações de '
                           'resgate imediato em 31/12.\n'
                           '• Disponibilidade de caixa líquida: o que sobra depois de descontar restos a pagar e '
                           'demais obrigações financeiras. Negativa = insuficiência de caixa.\n'
                           '• Restos a pagar (RP): despesas empenhadas e não pagas até 31/12. Processados (RPP): já '
                           'liquidadas. Não processados (RPNP): ainda não liquidadas.\n'
                           '• VPA/VPD: variação patrimonial aumentativa (entrada) / diminutiva (saída).\n'
                           '• Repasse recebido (4.5.1.1.2.02): o duodécimo, no Poder. Devolução (3.5.1.1.2.09 no '
                           'Poder; 4.5.1.1.2.09 no Executivo).\n'
                           '• Estorno: lançamento que anula, total ou parcialmente, outro lançamento.\n'
                           '• DDR: Disponibilidade por Destinação de Recursos (conta 8.2.1.1.1); em 31/12 é o '
                           'superávit financeiro.\n'
                           '• Fonte de recursos: código da origem do dinheiro. 1º dígito: 1 = do ano; 2 = de anos '
                           'anteriores. 500 = recursos não vinculados de impostos.'),
                          ('Unidade', 'Valores em R$ milhões (mi), correntes, sem correção pela inflação.')]},
 'metodo': {'titulo': 'O método em uma página (só variáveis e agregações oficiais)',
            'freq': '',
            'secoes': [('Passos',
                        '1. Ver o que MS entregou (extrato de entregas).\n'
                        '2. Caixa mês a mês: conta 1.1.1 da MSC por instituição.\n'
                        '3. Conferir com o caixa bruto que cada instituição publica no RGF Anexo 5.\n'
                        '4. Caixa líquida e insuficiência de caixa: RGF Anexo 5 (fórmula do MDF).\n'
                        '5. Superávit financeiro em 31/12: DDR 8.2.1.1.1 (MCASP).\n'
                        '6. Caixa por vinculação: linhas do RGF Anexo 5, pelo mapeamento oficial MSC → RGF da STN.\n'
                        '7. Duodécimo recebido: conta 4.5.1.1.2.02.\n'
                        '8. Devolução: conta 3.5.1.1.2.09 do Poder, conferida com a 4.5.1.1.2.09 do Executivo no '
                        'mesmo mês.\n'
                        '9. Superávit de duodécimos (DDR na fonte 500) × devolução do ano seguinte (NT 57145/2022).\n'
                        '10. Estornos e contas criadas pela STN em 2023: mostrados sem classificação.'),
                       ('Fundamentos',
                        '• Constituição, art. 168 e § 2º (EC 109/2021): duodécimos e restituição do saldo '
                        'financeiro.\n'
                        '• Lei 4.320/1964 (art. 36, restos a pagar; art. 43, superávit financeiro) e LRF (art. 55, '
                        'III, "a").\n'
                        '• MCASP 11ª ed. (Parte IV, 3.5.3.3; Parte V, 4.2.4). MDF 16ª ed. (item 04.05).\n'
                        '• Nota Técnica SEI 57145/2022/ME (§§ 32 a 37 e 60).\n'
                        '• Mapeamento MSC → RGF da STN (MDF 15ª ed. / MSC 2026).'),
                       ('Limites declarados',
                        '• A MSC existe na API só a partir de 2019; o Anexo 5 dos Poderes, de 2017 (DPE, de 2018).\n'
                        '• Sobra descontada das parcelas do ano seguinte não aparece em conta nenhuma.\n'
                        '• A MSC não informa o motivo de um estorno.')]},
 'conclusoes': {'titulo': 'Conclusões',
                'freq': '',
                'secoes': [('Saldos em conta',
                            '• É possível acompanhar mês a mês, desde jan/2019, o caixa de cada Poder/órgão de MS '
                            '(MSC, conta 1.1.1) e, desde 2022, a sua divisão pelas linhas oficiais do RGF Anexo 5.\n'
                            '• Em 31/12, MSC e RGF batem centavo a centavo de 2022 a 2025, salvo o TCE em 2022–2024 '
                            '(diferenças de R$ 3 mil a R$ 9 mil).\n'
                            '• O MP é quem mais acumula e mais tem dinheiro livre; TJ, MP e DPE têm a maior parte do '
                            'caixa em fundos e receitas vinculadas; a ALEMS terminou 2025 com insuficiência de caixa '
                            'de R$ 14,5 mi.\n'
                            '• Em out/2026 o caixa somado (R$ 851,5 mi) está no maior nível da série, com TJ (R$ '
                            '384,5 mi), MP (R$ 294,2 mi) e DPE (R$ 132,2 mi) nos maiores valores mensais.\n'
                            '• Poder Executivo: R$ 3,38 bi em caixa em 31/12/2025, cerca de 7 vezes o dos cinco '
                            'Poderes e órgãos somados; caixa líquida negativa em 2017–2019 e positiva desde 2020.'),
                           ('Devoluções',
                            '• De 2023 em diante, cinco devoluções com valor e mês exatos (ALEMS 2023, 2024, 2025; '
                            'TCE 2024, 2025), conferidas com o Executivo e, em 2024, com o parecer do TCE-MS.\n'
                            '• Quem devolve devolve exatamente o superávit de duodécimos apurado pela DDR, como '
                            'prevê a NT 57145/2022.\n'
                            '• O superávit do MP (R$ 8,6 a 8,8 mi desde 2022) e o do TCE de 2022 (R$ 24,5 mi) não '
                            'aparecem devolvidos.\n'
                            '• Antes de 2023 a "devolução" era repasse a menor ou estorno; não há conta própria.'),
                           ('Limitações',
                            '• Sobra descontada das parcelas não aparece em conta nenhuma.\n'
                            '• A MSC não informa o motivo de um estorno nem banco, agência ou conta.\n'
                            '• Diferenças pontuais entre MSC e RGF (ALEMS e TCE em 2019–2021; DPE) têm causa não '
                            'pública.\n'
                            '• Os números podem mudar se o Estado retificar as matrizes; o notebook baixa tudo de '
                            'novo.')]}}

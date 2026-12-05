#!/usr/bin/env python3
"""Botão "Ver relacionados": códigos TUSS da mesma área dos que já estão no pedido. Sem IA.

Versão 1 (03/12/2026). Pedido do Dr. Breno: o médico diz "cirurgia da sinusite maxilar" e,
se quiser, vê também etmoidectomia, sinusotomia frontal e esfenoidal, que são da mesma área.

Uso:  python3 -I relacionados.py [--data=2026-12-03] [--regiao] [--historico=COD,COD] CODIGO [CODIGO...]
      python3 -I relacionados.py --testes

Como monta a lista (nada entra no pedido sozinho: o médico clica em cada um):
- só códigos cirúrgicos (começam por 3) servem de base e entram na lista: nos demais grupos
  a numeração junta exames de órgãos diferentes (40201... tem colonoscopia, broncoscopia,
  histeroscopia e cistoscopia); pedido sem código cirúrgico devolve lista vazia;
- "mesma área" = códigos vigentes que começam pelos mesmos 5 dígitos de um código do pedido
  (30502... são os seios paranasais; 30501... o nariz; 30733... o joelho por artroscopia);
- com --regiao, mostra também os que começam pelos mesmos 3 dígitos (305... = nariz e seios
  paranasais juntos). A região pode ser grande (307... tem mais de 500 códigos), por isso a
  tela a mostra só quando o médico pede "ver mais da região", com campo de filtro;
- tira os códigos que já estão no pedido;
- ordem: primeiro os que o médico já usou em pedidos anteriores (--historico), depois os da
  mesma via do pedido (vídeo ou aberta, pela mesma leitura do conferidor), depois os demais,
  e dentro de cada grupo na ordem do código.
Saída: uma linha por código, "codigo | termo | motivo".
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from buscar_tuss import carregar, _data_iso  # noqa: E402
from conferir_saida import _via  # noqa: E402


def relacionados(codigos, data=None, historico=(), regiao=False, tabela=None):
    """codigos: os do pedido. Devolve [(codigo, termo, motivo)] na ordem de exibição."""
    tabela = tabela if tabela is not None else carregar(data)
    termos = dict(tabela)
    no_pedido = {c for c in codigos if c}
    vias = {_via(termos[c]) for c in no_pedido if c in termos} - {None}
    # base: só código cirúrgico que existe na tabela (código próprio de convênio não abre lista)
    base = {c for c in no_pedido if c in termos and c.startswith("3")}
    areas = {c[:5] for c in base}
    regioes = {c[:3] for c in base}
    hist = set(historico)
    saida = []
    for cod, termo in sorted(tabela):
        if cod in no_pedido or not cod.startswith("3"):
            continue
        if cod[:5] in areas:
            onde = "mesma área"
        elif regiao and cod[:3] in regioes:
            onde = "mesma região"
        else:
            continue
        if cod in hist:
            grupo, motivo = 0, f"{onde}; já usado em pedido anterior"
        elif vias and _via(termo) in vias:
            grupo, motivo = 1, f"{onde}; mesma via ({_via(termo)})"
        else:
            grupo, motivo = 2, onde
        saida.append((grupo, onde != "mesma área", cod, termo, motivo))
    saida.sort(key=lambda x: (x[1], x[0], x[2]))
    return [(c, t, m) for _, _, c, t, m in saida]


def _testes():
    tab = carregar("2026-12-03")
    falhas = 0

    def ok(cond, nome):
        nonlocal falhas
        falhas += not cond
        print(("passou: " if cond else "FALHOU: ") + nome)

    r = relacionados(["30502322"], tabela=tab)
    cods = [c for c, _, _ in r]
    ok("30502322" not in cods, "código do pedido não aparece de novo")
    ok(all(c.startswith("30502") for c in cods), "só a mesma área (30502) sem --regiao")
    ok({"30502314", "30502349", "30502357"} <= set(cods),
       "maxilar por vídeo sugere etmoidectomia, sinusotomia esfenoidal e frontal, todas por vídeo")
    vid = [c for c, _, m in r if "mesma via" in m]
    ok(vid and cods.index(vid[-1]) < len(vid), "os da mesma via (vídeo) vêm antes dos demais")
    ok(relacionados(["30502322"], data="2009-01-01") == [],
       "só vigentes na data: antes do início da tabela (13/02/2009) a lista sai vazia")
    r2 = relacionados(["30502322"], tabela=tab, historico=["30502276"])
    ok(r2[0][0] == "30502276" and "pedido anterior" in r2[0][2],
       "código usado antes pelo médico vem primeiro")
    r3 = relacionados(["30502322"], tabela=tab, regiao=True)
    c3 = [c for c, _, _ in r3]
    ok("30501539" in c3 and c3.index("30501539") > c3.index("30502314"),
       "--regiao acrescenta o nariz (30501) depois da mesma área")
    ok(relacionados([], tabela=tab) == [], "pedido sem código: lista vazia")
    ok(relacionados(["99999999"], tabela=tab) == [], "código que não existe: lista vazia")
    r4 = relacionados(["30502322", "30501539"], tabela=tab)
    ok(all(c[:5] in ("30502", "30501") for c, _, _ in r4) and "30501539" not in [c for c, _, _ in r4],
       "dois códigos de áreas diferentes: junta as duas áreas")
    r5 = relacionados(["40201066"], tabela=tab)
    ok(r5 == [], "código não cirúrgico (cistoscopia 40201066) não abre lista de exames de outros órgãos")
    r6 = relacionados(["31102360", "40201066"], tabela=tab, regiao=True)
    ok(r6 and all(c.startswith("3") for c, _, _ in r6), "com código cirúrgico junto, só entram códigos cirúrgicos")
    ok(relacionados(["30599999"], tabela=tab) == [],
       "código próprio de convênio que começa por 3 e não existe na TUSS não abre lista")
    print(f"13 testes, falhas: {falhas}")
    return 1 if falhas else 0


def main(argv):
    args = argv[1:]
    if args == ["--testes"]:
        return _testes()
    data, regiao, hist = None, False, []
    while args and args[0].startswith("--"):
        a = args.pop(0)
        if a.startswith("--data="):
            data = a.split("=", 1)[1]
        elif a == "--regiao":
            regiao = True
        elif a.startswith("--historico="):
            hist = [c.strip() for c in a.split("=", 1)[1].split(",") if c.strip()]
    if not args:
        print(__doc__)
        return 2
    try:
        _data_iso(data)
    except ValueError as e:
        print("ERRO:", e)
        return 2
    for c, t, m in relacionados(args, data=data, historico=hist, regiao=regiao):
        print(f"{c} | {t} | {m}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

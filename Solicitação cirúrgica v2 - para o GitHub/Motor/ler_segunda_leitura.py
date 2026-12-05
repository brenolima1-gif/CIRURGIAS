#!/usr/bin/env python3
"""Lê a resposta da Etapa C (segunda leitura) sem IA e decide o que a tela mostra.

Uso: python3 ler_segunda_leitura.py PEDIDO.md RESPOSTA.txt [--json]

Formato esperado da resposta: a linha SEM_DIVERGENCIA, ou uma linha por problema, cada
uma um objeto JSON com as chaves "secao", "trecho", "problema" e "fonte" (texto); e, por
último, a linha FIM_SEGUNDA_LEITURA (sem ela a resposta pode ter sido cortada).

Resultado:
- "sem_divergencia": nada a destacar.
- "destaques": lista; cada item traz "localizado" = True se o trecho existe literalmente
  na seção indicada do pedido (espaços em sequência contam como um). Trecho não localizado aparece na lista
  de avisos da tela, sem destaque no texto, com a marca "trecho não localizado".
- "indisponivel": resposta vazia, fora do formato ou ilegível. A tela diz "segunda leitura
  indisponível"; nunca vira "sem divergência".

Saída: 0 sem divergência; 1 há destaques; 3 indisponível; 2 erro nos argumentos ou
arquivo ausente, que a plataforma também mostra como "segunda leitura indisponível".
"""
import json
import re
import sys
import unicodedata

CHAVES = {"secao", "trecho", "problema", "fonte"}


def _n(s):
    s = unicodedata.normalize("NFC", s)
    s = re.sub(r"[​-‏⁠﻿]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def ler(pedido, resposta):
    linhas = [l.strip() for l in resposta.splitlines() if l.strip() and not l.strip().startswith("```")]
    if not linhas:
        return {"estado": "indisponivel", "motivo": "resposta vazia"}
    if linhas[-1] != "FIM_SEGUNDA_LEITURA":
        return {"estado": "indisponivel", "motivo": "falta FIM_SEGUNDA_LEITURA (resposta cortada?)"}
    linhas = linhas[:-1]
    if linhas == ["SEM_DIVERGENCIA"]:
        return {"estado": "sem_divergencia", "destaques": []}
    if not linhas:
        return {"estado": "indisponivel", "motivo": "nenhum conteúdo antes do fim"}
    secoes, atual = {}, None
    for l in pedido.splitlines():
        m = re.match(r"\s*##\s+([A-Za-z_]+)", l)  # "## EXAMES_DE_CONSULTORIO: Nasofibroscopia"
        if m:
            atual = m.group(1).upper()
            secoes.setdefault(atual, "")  # vários blocos de exame: o conteúdo se soma
        elif atual:
            secoes[atual] += l + "\n"
    destaques = []
    for i, l in enumerate(linhas, 1):
        try:
            o = json.loads(l)
        except ValueError:
            return {"estado": "indisponivel", "motivo": f"linha {i} não é JSON"}
        if not isinstance(o, dict) or set(o) != CHAVES or \
                not all(isinstance(o[k], str) and o[k].strip() for k in CHAVES):
            return {"estado": "indisponivel", "motivo": f"linha {i} sem as quatro chaves preenchidas"}
        m = re.match(r"\s*(?:##\s*)?([A-Za-z_]+)", o["secao"])
        nome = m.group(1).upper() if m else ""
        tr = _n(o["trecho"])
        # trecho curto demais não localiza nada com segurança: vai só para a lista de avisos
        o["localizado"] = len(tr) >= 4 and tr in _n(secoes.get(nome, ""))
        destaques.append(o)
    return {"estado": "destaques", "destaques": destaques}


def _testes():
    p = ("## RELATORIO_CLINICO\nPaciente refere cerca de quatro episódios.\n## JUSTIFICATIVA\n"
         "Quatro episódios | à direita.\n## EXAMES_DE_CONSULTORIO: Nasofibroscopia\nEdema em meato médio.\n"
         "## EXAMES_DE_CONSULTORIO: Audiometria\nLimiares normais.\n")
    F = "\nFIM_SEGUNDA_LEITURA"
    j = '{"secao":"%s","trecho":"%s","problema":"p","fonte":"f"}'
    casos = [
        ("SEM_DIVERGENCIA" + F, "sem_divergencia", None),
        ("SEM_DIVERGENCIA", "indisponivel", None),
        ("", "indisponivel", None),
        (j % ("EXAMES_DE_CONSULTORIO", "Edema em meato") + F, "destaques", True),
        (j % ("EXAMES_DE_CONSULTORIO", "Limiares normais") + F, "destaques", True),
        (j % ("EXAMES_DE_CONSULTORIO: Nasofibroscopia", "Edema em meato") + F, "destaques", True),
        (j % ("## JUSTIFICATIVA", "Quatro episódios") + F, "destaques", True),
        (j % ("JUSTIFICATIVA", "a") + F, "destaques", False),
        ("```json\n" + j % ("JUSTIFICATIVA", "Quatro episódios") + "\n```" + F, "destaques", True),
        (F, "indisponivel", None),
        ("SEM_DIVERGENCIA\nalgo" + F, "indisponivel", None),
        ("JUSTIFICATIVA | x | y | z" + F, "indisponivel", None),
        (j % ("JUSTIFICATIVA", "Quatro episódios | à  direita") + F, "destaques", True),
        (j % ("JUSTIFICATIVA", "cinco episódios") + F, "destaques", False),
        (j % ("REGIME", "Paciente") + F, "destaques", False),
        (j % ("RELATORIO_CLINICO", "Quatro episódios | à direita") + F, "destaques", False),
        (j % ("JUSTIFICATIVA", "Quatro episódios") + "\n" + j % ("JUSTIFICATIVA", "x"), "indisponivel", None),
        (j % ("JUSTIFICATIVA", "") + F, "indisponivel", None),
        ('{"secao":"X","trecho":"t","problema":"p"}' + F, "indisponivel", None),
    ]
    falhas = 0
    for resp, estado, loc in casos:
        r = ler(p, resp)
        ok = r["estado"] == estado and (loc is None or r["destaques"][0]["localizado"] == loc)
        falhas += not ok
        print(("passou" if ok else "FALHOU") + f": {resp[:50]!r} -> {r['estado']}")
    print(f"{len(casos)} testes, falhas: {falhas}")
    return 1 if falhas else 0


def main(argv):
    if argv[1:] == ["--testes"]:
        return _testes()
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    try:
        pedido = open(args[0], encoding="utf-8").read()
        resposta = open(args[1], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"ERRO: {e}")
        return 2
    r = ler(pedido, resposta)
    if "--json" in argv:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    elif r["estado"] == "indisponivel":
        print(f"segunda leitura indisponível ({r['motivo']})")
    elif r["estado"] == "sem_divergencia":
        print("SEM_DIVERGENCIA")
    else:
        for d in r["destaques"]:
            marca = "" if d["localizado"] else " [trecho não localizado]"
            print(f"DESTAQUE {d['secao']}: \"{d['trecho']}\": {d['problema']}{marca}")
    return {"sem_divergencia": 0, "destaques": 1, "indisponivel": 3}[r["estado"]]


if __name__ == "__main__":
    sys.exit(main(sys.argv))

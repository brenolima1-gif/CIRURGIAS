"""Confere um pedido gerado pela IA antes de mostrá-lo ao médico. Versão 7 (03/12/2026).

Princípio: a tabela PROCEDIMENTOS é a única parte do pedido que leva código ao convênio, e
a plataforma a imprime a partir das linhas aprovadas aqui. Ela é corrigida à força só no
que uma máquina sem IA sabe com certeza; o que depende de sentido (a linha é mesmo o
procedimento dito? a via é a dita?) é só destacado, nunca apagado nem trocado, porque
comparar palavras não sabe que facectomia é cirurgia de catarata. O
texto corrido é lido e assinado pelo médico; nele, número com cara de código vira ALERTA
(destaque amarelo na tela), nunca apaga o pedido.

Cabeçalho, título, paciente e fecho (com assinatura, local, data e hora) não são escritos
pela IA: a plataforma os monta a partir do perfil do médico e do cadastro.

Resultado: lista de mensagens, cada uma com nível, linha (ou nenhuma) e AÇÃO que a
plataforma executa. Com --json sai em JSON para a plataforma ler sem interpretar texto.

  nível FORMATO, ação "gerar_de_novo": estrutura ilegível (seção faltando, repetida, fora
      de ordem ou desconhecida, texto fora das seções, tabela PROCEDIMENTOS quebrada). O
      pedido não aparece; gera de novo uma vez; se falhar de novo, folha vazia com "não foi
      possível montar o pedido automaticamente".
  nível LINHA:
      "a_confirmar": a linha vira código [A CONFIRMAR], origem "sem código", não conferida
          (código fora da lista ou do pacote, fora de vigência, termo diferente da tabela
          ou, para código próprio de convênio do pacote, diferente da descrição do pacote,
          número escondido na linha, termo que nega o que foi dito, texto livre sem código
          que não é procedimento dito);
      "desmarcar": a linha fica como está, mas não conferida (conferido "sim" indevido);
      "corrigir_campo": o campo indicado na chave "campo" (lado, quantidade ou origem) fica
          [A CONFIRMAR] e a linha não conferida; o código fica;
      "acrescentar": entra uma linha [A CONFIRMAR] com o nome do procedimento que faltou
          (chave "procedimento"; para item de pacote, também a chave "codigo")
          (quando a Etapa B disse sem indicação, quando a linha possível nega o que foi
          dito, ou quando um procedimento do pacote sumiu); tabela sem nenhuma linha é
          FORMATO;
      "sem_principal": principal inválido ou não exatamente um: nenhuma linha fica
          principal até o médico marcar.
  Origem coerente com o código é certeza: origem "pacote" em código que não está no
  pacote, ou "sem código" com código preenchido, viram "a_confirmar".
  nível ALERTA, ação "destacar": o pedido aparece como está, com o trecho destacado
      (número com cara de código no texto; código do pacote fora da TUSS, que pode ser
      código próprio de convênio; quantidade alta; linha que as palavras não ligam a um
      procedimento dito; procedimento dito sem linha própria, que pode estar coberto por
      outro código; via diferente da dita quando há candidato com a via dita; termo que
      exclui algo dito; código repetido no mesmo lado).
  Todas as mensagens vão também para o painel de avisos.

Código de saída: 0 tudo certo; 1 só LINHA/ALERTA; 3 FORMATO; 2 argumentos errados;
4 falha do próprio conferidor. Saída diferente de 0 e 1, ou conferidor que não responde,
é tratada como FORMATO: nunca liberar sem conferência.

Uso:  python3 -I conferir_saida.py <saida.md> <candidatos.txt> --termos=<termos da Etapa A>
          [--pacote=<pacote.txt>] [--data=AAAA-MM-DD ou DD/MM/AAAA] [--json]
<pacote.txt>: "código | termo | qtd N | lado X" por linha.

O que confere na tabela PROCEDIMENTOS:
 1. Código está nos candidatos ou no pacote, existe na TUSS vigente na data da consulta e
    tem o termo idêntico ao da tabela (código de pacote fora da TUSS: ALERTA).
 2. Origem "sugerido", "pacote" ou "sem código", coerente com o código.
 3. Pareamento máximo entre procedimentos da Etapa A e linhas (a ordem das linhas não
    importa): uma linha serve a um procedimento se o código está entre os resultados que
    têm o nome do procedimento na busca daquele termo (vale também para código de
    pacote), ou se é linha "sem código" cujo
    texto tem palavras do termo. Termo que nega o que foi dito nunca serve. Procedimento
    sem linha: ALERTA (um código pode cobrir dois procedimentos ditos, como a
    adeno-amigdalectomia), ou "acrescentar" se a linha nega o dito. Linha sem procedimento: ALERTA, ou "a_confirmar" se nega o dito ou é texto
    livre sem código.
 4. Conferido "sim" só em linha de pacote sem lado ("Não se aplica"), sem alteração e que
    corresponde a um procedimento citado na consulta (Etapa A). Item de pacote que o médico
    não citou entra não conferido.
 5. Quantidade inteira >= 1 (acima de 10: ALERTA); lado e principal dentro das listas;
    exatamente um principal; código repetido em lados diferentes é aceito (duas lesões,
    lado de cada uma); no mesmo lado: ALERTA (usar quantidade).
 6. Nenhum número de 8 ou mais dígitos fora da coluna código; linha "sem código" sem
    dígitos no texto.
Limite: a conferência garante a origem do código (tabela oficial, busca do procedimento
indicado ou pacote do médico), não que é o melhor entre os candidatos. Por isso todo
código sugerido sai não conferido e o médico confere um a um.
"""
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from buscar_tuss import carregar, notas_termo, _data_iso, _palavras, _raiz, _norm as _norm_b, _conflito  # noqa: E402

LADOS = {"Direito", "Esquerdo", "Bilateral", "Não se aplica", "[A CONFIRMAR]"}
CABECALHO = ["código", "termo tuss", "qtd", "lado", "principal", "origem", "conferido"]
ORIGENS = {"sugerido", "pacote", "sem código"}
ORDEM = ["REGIME", "RELATORIO_CLINICO", "EXAME_FISICO", "EXAMES_DE_CONSULTORIO",
         "EXAMES_COMPLEMENTARES", "JUSTIFICATIVA", "CID", "PROCEDIMENTOS",
         "MATERIAIS_HOSPITAL", "OPME", "FORNECEDORES", "AVISOS"]
OBRIGATORIAS = {"REGIME", "RELATORIO_CLINICO", "EXAME_FISICO", "JUSTIFICATIVA", "CID",
                "PROCEDIMENTOS", "AVISOS"}
SEP = r"[\s.\-/_,:;·•–—=+*'\"|()\[\]]{0,5}"


def _limpo(txt):
    """Tira caracteres invisíveis. Mantém ª e º (fazem parte de termos TUSS)."""
    txt = unicodedata.normalize("NFC", txt)
    return "".join(ch for ch in txt if unicodedata.category(ch) != "Cf")


def numeros_longos(txt, com_trecho=False):
    """Números com 8 ou mais dígitos. Com com_trecho=True devolve (dígitos, trecho, texto
    anterior, picado): picado=True quando o número só aparece juntando separadores."""
    txt = unicodedata.normalize("NFKC", txt)
    txt = re.sub(r"(?<=\d)[Oo](?=\d)", "0", txt)       # letra O no lugar do zero
    txt = re.sub(r"(?<=\d)[lI](?=\d)", "1", txt)       # letra l ou I no lugar do um
    achados = []
    # 1) números inteiros de 8+ dígitos, como estão escritos; saem do texto
    for m in re.finditer(r"(?<!\d)\d{8,}(?!\d)", txt):
        achados.append((m.group(), m.group(), txt[max(0, m.start() - 25):m.start()], False)
                       if com_trecho else m.group())
    txt = re.sub(r"(?<!\d)\d{8,}(?!\d)", " | ", txt)
    # 2) no resto, números picados por separadores (disfarces)
    for m in re.finditer(r"\d(?:" + SEP + r"\d)*", txt):
        d = re.sub(r"\D", "", m.group())
        if len(d) >= 8:
            achados.append((d, m.group(), txt[max(0, m.start() - 25):m.start()], True)
                           if com_trecho else d)
    return achados


def _data_ou_norma(trecho, antes):
    """Data válida (DD/MM/AAAA, DD.MM.AAAA, AAAA-MM-DD) ou número de norma com o nome dela."""
    m = re.fullmatch(r"(\d{1,2})[/.\-](\d{1,2})[/.\-]((?:19|20)\d{2})", trecho)
    if m and 1 <= int(m.group(1)) <= 31 and 1 <= int(m.group(2)) <= 12:
        return True
    m = re.fullmatch(r"((?:19|20)\d{2})-(\d{2})-(\d{2})", trecho)
    if m and 1 <= int(m.group(2)) <= 12 and 1 <= int(m.group(3)) <= 31:
        return True
    return bool(re.fullmatch(r"\d{1,3}(?:\.\d{3})?/(?:19|20)\d{2}", trecho)
                and re.search(r"(?i)\b(resolu[cç][aã]o|rn|lei|cfm|ans|portaria|decreto)\b[^\d]{0,12}$", antes))


def _secoes(texto):
    partes = re.split(r"^## (.*)$", texto, flags=re.M)
    return partes[0], [(partes[i].strip(), partes[i + 1]) for i in range(1, len(partes) - 1, 2)]


def _nome(n):
    return n.split(":")[0].strip()


def _celulas(linha):
    return [c.strip() for c in linha.strip().strip("|").split("|")]


def ler_pacote(caminho):
    """{código: (qtd, lado)} do pacote confirmado. Lê pela coluna; normaliza acentos."""
    pac = {}
    if not caminho:
        return pac
    for l in _limpo(open(caminho, encoding="utf-8").read()).splitlines():
        c = _celulas(l)
        if c and re.fullmatch(r"\d{8}", c[0]):
            qtd = re.fullmatch(r"qtd\s*(\d+)", c[2]) if len(c) > 2 else None
            lado = re.fullmatch(r"lado(?: padrão)?\s+(.+)", c[3]) if len(c) > 3 else None
            pac[c[0]] = (qtd.group(1) if qtd else None, lado.group(1).strip() if lado else None)
    return pac


def ler_pacote_termos(caminho):
    """{código: termo} do pacote (para casar código próprio de convênio com o que foi dito)."""
    if not caminho:
        return {}
    return {c[0]: c[1] for c in (_celulas(l) for l in _limpo(open(caminho, encoding="utf-8").read()).splitlines())
            if len(c) > 1 and re.fullmatch(r"\d{8}", c[0])}


def _termos(caminho):
    if not caminho:
        return []
    return [l.strip().strip("`").lstrip("-* ").strip()
            for l in _limpo(open(caminho, encoding="utf-8").read()).splitlines()
            if l.strip() and not l.strip().startswith("SEM_INDICACAO")]


def _formato(antes, secoes):
    erros = []
    if antes.strip():
        erros.append("texto antes da primeira seção")
    nomes = [_nome(n) for n, _ in secoes]
    for n in nomes:
        if n not in ORDEM:
            erros.append(f"seção desconhecida '{n}'")
    for n in sorted(set(nomes)):
        if nomes.count(n) > 1 and n != "EXAMES_DE_CONSULTORIO":  # um bloco por exame é permitido
            erros.append(f"seção '{n}' repetida")
    conhecidas = [ORDEM.index(n) for n in nomes if n in ORDEM]
    if conhecidas != sorted(conhecidas):
        erros.append("seções fora da ordem da instrução")
    for n in sorted(OBRIGATORIAS - set(nomes)):
        erros.append(f"falta a seção obrigatória '{n}'")
    for n, _ in secoes:
        if ":" in n and _nome(n) != "EXAMES_DE_CONSULTORIO":
            erros.append(f"título de seção com complemento: '{n}'")
    return erros


def _cobertura(consulta, termo_tuss):
    """Fração das palavras do termo TUSS que aparecem no que foi dito. Desempata: para
    "cistoscopia", "Cistoscopia e/ou uretroscopia" ganha de "Biópsia endoscópica de bexiga
    (inclui cistoscopia)"."""
    q = [_raiz(p) for p in _palavras(consulta)]
    t = _palavras(termo_tuss)
    if not t:
        return 0.0
    return sum(any(w.startswith(r) or r.startswith(_raiz(w)) for r in q) for w in t) / len(t)


VIDEO = ("video", "laparosc", "endosc", "artrosc", "toracosc", "histerosc", "cistosc",
         "ureterosc", "robo", "flexivel")
ABERTA = ("aberta", "convencional", "laparotomia", "toracotomia", "caldwell", "via oral",
          "sem video", "nao video")


def _via(texto):
    """'vídeo', 'aberta' ou None. Usa as palavras do texto; "com ou sem vídeo", "qualquer
    técnica" e termos sem indicação de via devolvem None (nada a comparar)."""
    t = " " + _norm_b(texto) + " "
    if "incruent" in t or "conservador" in t:
        return "incruenta (sem cirurgia)"
    if "com ou sem video" in t or "qualquer via" in t:
        return None
    if any(a in t for a in ABERTA):
        return "aberta"
    if any(v in t for v in VIDEO):
        return "vídeo"
    return None


def _exclusao(termo):
    """Raízes das palavras que o termo TUSS diz não cobrir ("exclui implante de esfíncter
    artificial", "não inclui a linfadenectomia", "exceto a prótese")."""
    bruto = unicodedata.normalize("NFKD", termo).encode("ascii", "ignore").decode().lower()
    out = set()
    for m in re.finditer(r"\b(?:exceto|exclui\w*|excluindo|nao inclu\w*)\b([^()]*?)(?=\)| - |$)", bruto):
        out |= {_raiz(p) for p in _palavras(m.group(1))}
    return out


def _pareamento(serve):
    """Pareamento ótimo. serve[t] = {linha: nota} das linhas que servem ao termo t.
    Maximiza primeiro o número de procedimentos pareados e depois a soma das notas, de
    modo que cada procedimento fica com a linha que melhor o descreve, qualquer que seja a
    ordem das linhas. Devolve {termo: linha}."""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def melhor(t, usadas):
        if t == len(serve):
            return (0, 0.0, ())
        res = melhor(t + 1, usadas)  # termo t sem linha
        for j, nota in serve[t].items():
            if j in usadas:
                continue
            n, soma, pares = melhor(t + 1, usadas | frozenset([j]))
            cand = (n + 1, soma + nota, ((t, j),) + pares)
            if cand[:2] > res[:2]:
                res = cand
        return res

    return dict(melhor(0, frozenset())[2])


def conferir(saida, candidatos, pacote=None, termos=None, data=None):
    """Devolve lista de mensagens {nivel, acao, linha, msg}."""
    M = []

    def msg(nivel, acao, texto, linha=None, **extra):
        # extra: "campo" (corrigir_campo) e "procedimento"/"codigo" (acrescentar), para a
        # plataforma agir sem interpretar a frase
        M.append({"nivel": nivel, "acao": acao, "linha": linha, "msg": texto, **extra})

    texto = _limpo(open(saida, encoding="utf-8").read())
    if termos is None:
        msg("FORMATO", "gerar_de_novo", "conferência chamada sem os termos da Etapa A")
        return M
    lista_termos = _termos(termos)
    if texto.strip().startswith("SEM_INDICACAO_CIRURGICA"):
        linhas = [l for l in texto.strip().splitlines() if l.strip()]
        if len(linhas) != 1:
            msg("FORMATO", "gerar_de_novo", "SEM_INDICACAO_CIRURGICA acompanhado de outro conteúdo")
        for n in numeros_longos(texto):
            msg("ALERTA", "destacar", f"número {n} na linha SEM_INDICACAO")
        for t in lista_termos:
            msg("LINHA", "acrescentar", f"a primeira leitura encontrou este procedimento indicado: '{t}'; conferir a conduta",
                procedimento=t)
        return M

    antes, secoes = _secoes(texto)
    for e in _formato(antes, secoes):
        msg("FORMATO", "gerar_de_novo", e)
    corpo = {}
    for n, c in secoes:
        corpo[_nome(n)] = corpo.get(_nome(n), "") + c
    if "PROCEDIMENTOS" not in corpo:
        return M
    brutas = [l for l in corpo["PROCEDIMENTOS"].splitlines() if l.strip()]
    linhas = [l for l in brutas if l.strip().startswith("|")]
    if len(linhas) != len(brutas):
        msg("FORMATO", "gerar_de_novo", "texto solto dentro de PROCEDIMENTOS, fora da tabela")
    if len(linhas) < 3 or [c.lower() for c in _celulas(linhas[0])] != CABECALHO \
            or not re.fullmatch(r"[\s|:-]+", linhas[1]):
        msg("FORMATO", "gerar_de_novo", "tabela PROCEDIMENTOS sem o cabeçalho esperado ou sem linhas")
        return M
    for i, l in enumerate(linhas[2:], 1):
        if len(_celulas(l)) != 7:
            msg("FORMATO", "gerar_de_novo", f"tabela PROCEDIMENTOS quebrada: linha {i} com {len(_celulas(l))} colunas")
    if M:
        return M

    vig, fora = carregar(data, com_vencidos=True)
    tabela = dict(vig)
    todos_tuss = set(tabela) | set(fora)
    cand = set(re.findall(r"^(\d{8})\b", open(candidatos, encoding="utf-8").read(), re.M))
    pac_termos0 = ler_pacote_termos(pacote)
    pac = ler_pacote(pacote)
    rows = [_celulas(l) for l in linhas[2:]]
    vistos, principais = {}, 0

    for i, (cod, termo, qtd, lado, princ, origem, conf) in enumerate(rows, 1):
        for col in ((qtd, lado, princ, origem, conf) if termo == tabela.get(cod) else
                    (termo, qtd, lado, princ, origem, conf)):  # termo idêntico ao da tabela pode ter números
            for n in numeros_longos(col):
                msg("LINHA", "a_confirmar", f"número {n} fora da coluna código", i)
        if princ not in ("sim", "não"):
            msg("LINHA", "sem_principal", f"principal inválido '{princ}'", i)
        if origem not in ORIGENS:
            msg("LINHA", "corrigir_campo", f"origem inválida '{origem}'", i, campo="origem")
        if re.fullmatch(r"\d{8}", cod):
            vistos.setdefault(cod, []).append(lado)
            if len(vistos[cod]) > 1 and lado in vistos[cod][:-1]:
                msg("ALERTA", "destacar", f"código {cod} repetido no mesmo lado: conferir se é quantidade", i)
            if cod not in cand and cod not in pac:
                msg("LINHA", "a_confirmar", f"{cod} não veio dos candidatos nem do pacote", i)
            if cod not in tabela:
                if cod in pac and cod not in todos_tuss:
                    msg("ALERTA", "destacar", f"{cod} do pacote não existe na TUSS (código próprio de convênio?)", i)
                else:
                    msg("LINHA", "a_confirmar", f"{cod} não existe na TUSS vigente na data", i)
            elif termo != tabela[cod]:
                msg("LINHA", "a_confirmar", f"termo diferente da TUSS para {cod}", i)
            if cod not in todos_tuss and cod in pac_termos0 and \
                    " ".join(_limpo(termo).split()) != " ".join(_limpo(pac_termos0[cod]).split()):
                msg("LINHA", "a_confirmar", f"termo diferente do pacote para {cod}", i)
            if origem == "pacote" and cod not in pac:
                msg("LINHA", "a_confirmar", f"origem 'pacote' mas {cod} não está no pacote", i)
            if origem == "sem código":
                msg("LINHA", "a_confirmar", "origem 'sem código' com código preenchido", i)
        elif cod == "[A CONFIRMAR]":
            if origem != "sem código":
                msg("LINHA", "corrigir_campo", f"código [A CONFIRMAR] com origem '{origem}'", i, campo="origem")
            if re.search(r"\d", termo):
                msg("LINHA", "a_confirmar", "linha sem código com dígitos no texto", i)
        else:
            msg("LINHA", "a_confirmar", f"código em formato inválido '{cod}'", i)
        if conf not in ("sim", "não"):
            msg("LINHA", "desmarcar", f"conferido inválido '{conf}'", i)
        if lado not in LADOS:
            msg("LINHA", "corrigir_campo", f"lado inválido '{lado}'", i, campo="lado")
        if not re.fullmatch(r"[1-9]\d*", qtd):
            msg("LINHA", "corrigir_campo", f"quantidade inválida '{qtd}'", i, campo="quantidade")
        elif int(qtd) > 10:
            msg("ALERTA", "destacar", f"quantidade alta ({qtd})", i)
        principais += princ == "sim"
    if principais != 1:
        msg("LINHA", "sem_principal", f"{principais} procedimentos principais (esperado 1)")

    # pareamento máximo: procedimento da Etapa A x linha (a ordem das linhas não importa)
    pac_termos = ler_pacote_termos(pacote)
    serve = []
    for t in lista_termos:
        notas = notas_termo(t, vig)
        por_cod = {c: n + 0.1 * _cobertura(t, termo_tuss) for (c, termo_tuss), n in notas.items()}
        fortes = {c: n for c, n in por_cod.items() if n >= 1} or por_cod
        ok = {}
        for j, r in enumerate(rows):
            cod, termo, origem = r[0], r[1], r[5]
            if cod in fortes:
                ok[j] = fortes[cod]
            elif cod in pac_termos and cod not in tabela:
                n = max(notas_termo(t, [(cod, pac_termos[cod])]).values(), default=0) \
                    + 0.1 * _cobertura(t, pac_termos[cod])
                if n >= 1:
                    ok[j] = n
            elif cod == "[A CONFIRMAR]" and origem == "sem código" \
                    and notas_termo(t, [("x", termo)]):
                ok[j] = 0.5
        serve.append(ok)
    par = _pareamento(serve)
    # Via: só destaca quando há, entre os candidatos, um termo com a via dita. Comparar
    # palavras não diz qual procedimento é o certo; isso é do médico. Por isso a conferência
    # não recomenda outro código nem apaga o escolhido por diferença de palavras.
    termos_cand = dict(re.findall(r"^(\d{8})\s*\|\s*(.+?)\s*$", open(candidatos, encoding="utf-8").read(), re.M))
    for t, j in par.items():
        if rows[j][0] == "[A CONFIRMAR]":
            continue
        dito = lista_termos[t]
        excl = _exclusao(rows[j][1])
        ditas = {_raiz(p) for p in _palavras(dito)}
        comum = sorted(p for p in excl if any(p.startswith(d) or d.startswith(p) for d in ditas))
        if comum:
            msg("ALERTA", "destacar", f"o termo da linha diz que não cobre algo que foi dito "
                f"({', '.join(comum)}): conferir se falta outro código", j + 1)
        via_d, via_t = _via(dito), _via(rows[j][1])
        if via_t is None and via_d == "vídeo":
            via_t = "sem menção a vídeo"
        if via_t and via_t.startswith("incruenta") and "cirurg" in _norm_b(dito):
            via_d = "cirúrgico"
        if not (via_d and via_t and via_d != via_t):
            continue
        alternativa = [c for c, tt in termos_cand.items() if c != rows[j][0]
                       and notas_termo(dito, [(c, tt)]) and
                       (_via(tt) == via_d or (via_d == "cirúrgico" and not (_via(tt) or "").startswith("incruenta")))]
        if alternativa:
            msg("ALERTA", "destacar", f"via diferente: foi dito '{dito}' ({via_d}) e o termo da linha é "
                f"{via_t}; há candidato com a via dita", j + 1)
    usadas = set(par.values())
    for t, termo in enumerate(lista_termos):
        if t not in par:
            if not rows or any(_conflito(termo, r[1]) for r in rows):
                msg("LINHA", "acrescentar", f"faltou o procedimento indicado: '{termo}'", procedimento=termo)
            else:
                msg("ALERTA", "destacar", f"'{termo}' sem linha própria: conferir se outro código o cobre "
                    "ou se falta uma linha")
    pareados = {rows[j][0] for j in usadas}
    for j, r in enumerate(rows):
        cod = r[0]
        if j in usadas or cod in pac:
            continue
        if cod in pareados and len(set(vistos.get(cod, []))) == len(vistos.get(cod, [])):
            continue  # outra linha do mesmo código em outro lado (Direito/Esquerdo, duas lesões)
        if cod == "[A CONFIRMAR]" or any(_conflito(t, r[1]) for t in lista_termos):
            # sinal seguro: texto livre sem código que não é procedimento dito, ou termo que
            # nega o que foi dito ("sem colangiografia" para "com colangiografia")
            motivo = "nega o que foi dito" if cod != "[A CONFIRMAR]" else "não corresponde a procedimento dito"
            msg("LINHA", "a_confirmar", f"linha {motivo} ({cod} {r[1]})", j + 1)
        else:
            msg("ALERTA", "destacar", f"linha não ligada pelas palavras a um procedimento dito ({cod} {r[1]}): conferir", j + 1)
    for cod in pac:
        if cod not in vistos:
            msg("LINHA", "acrescentar", f"procedimento do pacote {cod} sumiu do pedido", codigo=cod,
                procedimento=ler_pacote_termos(pacote).get(cod, ""))

    # conferido "sim": só pacote sem lado, sem alteração e citado na consulta
    for j, (cod, termo, qtd, lado, princ, origem, conf) in enumerate(rows):
        pode = (origem == "pacote" and cod in pac and pac[cod] == (qtd, lado)
                and lado == "Não se aplica" and j in usadas)
        if conf == "sim" and not pode:
            msg("LINHA", "desmarcar", "conferido 'sim' não permitido: só item de pacote sem lado, "
                "sem alteração e citado na consulta", j + 1)

    # texto corrido: destaca código TUSS (qualquer disfarce) e número longo que não é data/norma
    codigos = set(vistos)
    for titulo, txt in secoes:
        nome = _nome(titulo)
        if nome == "PROCEDIMENTOS":
            continue
        for d, trecho, antes_, picado in numeros_longos(titulo + "\n" + txt, com_trecho=True):
            if nome == "AVISOS" and d in codigos:
                continue
            # número inteiro: destaca se é código TUSS ou não é data/norma;
            # número picado (datas com hora, listas de limiares, frequências): só se,
            # juntando os dígitos, dá exatamente um código TUSS
            m_d = re.fullmatch(r"\s*(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{4})\s*", trecho) if picado else None
            if m_d and 1 <= int(m_d[1]) <= 31 and 1 <= int(m_d[2]) <= 12 and 1900 <= int(m_d[3]) <= 2100:
                continue  # data plausível (31/10/2026), mesmo que os dígitos formem código
            if (picado and (d in todos_tuss or d[:8] in todos_tuss or d[-8:] in todos_tuss)) or \
                    (not picado and (d in todos_tuss or not _data_ou_norma(trecho, antes_))):
                msg("ALERTA", "destacar", f"número com cara de código ({trecho}) em '{nome}'")
    return M


def main():
    args = sys.argv[1:]
    opc = {a.split("=", 1)[0]: a.split("=", 1)[1] for a in args if a.startswith("--") and "=" in a}
    pos = [a for a in args if not a.startswith("--")]
    if len(pos) != 2:
        print("Uso: python3 -I conferir_saida.py <saida.md> <candidatos.txt> --termos= [--pacote=] [--data=] [--json]")
        return 2
    try:
        _data_iso(opc.get("--data"))
    except ValueError as e:
        print("ERRO:", e)
        return 2
    M = conferir(pos[0], pos[1], opc.get("--pacote"), opc.get("--termos"), opc.get("--data"))
    formato = any(m["nivel"] == "FORMATO" for m in M)
    if "--json" in args:
        print(json.dumps({"resultado": "FORMATO" if formato else "OK" if not M else "REVISAR",
                          "mensagens": M}, ensure_ascii=False, indent=1))
    else:
        for m in M:
            print(f"{m['nivel']} [{m['acao']}]" + (f" linha {m['linha']}" if m["linha"] else "") + f": {m['msg']}")
        print("OK" if not M else f"{len(M)} mensagem(ns)")
    return 3 if formato else 1 if M else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # o conferidor falhou: nunca liberar
        print("FALHA DO CONFERIDOR:", type(e).__name__, e)
        sys.exit(4)

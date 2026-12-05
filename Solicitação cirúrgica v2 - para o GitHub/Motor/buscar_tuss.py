"""Busca códigos na tabela TUSS 22 (procedimentos) da ANS, por número ou por nome.

Versão 2 (03/12/2026). Referência para a Monet: a IA só escolhe entre os candidatos que
esta busca devolve, e conferir_saida.py confere depois que ela obedeceu.

Uso:  python3 -I buscar_tuss.py [--data=2026-12-03] 30502322      (busca do médico na tela)
      python3 -I buscar_tuss.py --so-nomes --data=03/12/2026 "termo"   (termos da Etapa A)
      python3 -I buscar_tuss.py "colecistectomia videolaparoscópica" "reconstrução LCA"

Como busca:
- ignora acento, maiúscula, hífen e palavras vazias (de, do, por, via...);
- compara pelo começo da palavra (todas as letras menos as 3 últimas, no mínimo 6): "videolaparoscópica" acha
  "videolaparoscopia", "artroscopia" acha "videoartroscópico";
- expande siglas e sinônimos da tabela SINONIMOS (exemplo inicial: precisa crescer com o uso);
- resultados com a primeira palavra do termo (o nome do procedimento) vêm primeiro; sem
  ela, o resultado só entra se tiver metade ou mais das palavras (pega termos TUSS que
  começam pela doença: "Ruptura do manguito rotador...");
- só devolve código vigente na data da consulta (--data=AAAA-MM-DD; sem ela, hoje), e
  distingue código inexistente de código fora de vigência;
- avisa quando há mais resultados do que o limite mostra.
"""
import csv
import datetime
import os
import re
import sys
import unicodedata

TABELA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                      "03 Tabela TUSS 22 procedimentos (ANS 202611).csv")
VAZIAS = {"de", "do", "da", "dos", "das", "e", "em", "por", "com", "sem", "a", "o", "via",
          "na", "no", "ou", "para", "qualquer", "tecnica"}
# termo dito pelo médico -> termos adicionais procurados. Exemplo inicial.
SINONIMOS = {
    "adenotonsilectomia": ["adeno amigdalectomia"],
    "bimaleolar": ["tornozelo"],
    "catarata": ["facectomia"],
    "hemitireoidectomia": ["tireoidectomia parcial"],
    "timpanomastoidectomia": ["timpano mastoidectomia"],
    "cesarea": ["cesariana"],
    "septorrinoplastia": ["rinoplastia", "septoplastia"],
    "trimaleolar": ["tornozelo"],
    "adenoamigdalectomia": ["adeno amigdalectomia"],
    "hidrocelectomia": ["hidrocele correcao cirurgica"],
    "varicocelectomia": ["varicocele correcao cirurgica"],
    "abdominoplastia": ["dermolipectomia abdome"],
    "blefaroplastia": ["bolsas palpebrais"],
    "trabeculectomia": ["fistulizantes antiglaucomatosas"],
    "gastrectomia vertical": ["gastroplastia obesidade"],
    "sleeve": ["gastroplastia obesidade"],
    "lca": ["ligamento cruzado anterior"],
    "lcp": ["ligamento cruzado posterior"],
    "lipoma": ["tu partes moles", "lesao tumor pele"],
    "artroscopia": ["videoartroscopico"],
    "artroscopica": ["videoartroscopico"],
    "laparoscopia": ["videolaparoscopia"],
    "laparoscopica": ["videolaparoscopia"],
    "endoscopica": ["videoendoscopia"],
    "adenoamigdalectomia": ["adeno amigdalectomia"],
    "hernia": ["herniorrafia", "hernioplastia"],
    "hernioplastia": ["herniorrafia"],
    "herniorrafia": ["herniorrafia"],
    "vlp": ["videolaparoscopia", "laparoscopica"],
    "videolaparoscopica": ["laparoscopica"],
    "videolaparoscopia": ["laparoscopica"],
    "fess": ["sinusectomia maxilar videoendoscopia", "etmoidectomia intranasal videoendoscopia"],
    "rtu": ["resseccao endoscopica"],
    "ressecção transuretral": ["resseccao endoscopica"],
    "resseccao transuretral": ["resseccao endoscopica"],
    "fimose": ["postectomia"],
    "ureterolitotripsia": ["ureterorrenolitotripsia"],
    "duplo j": ["colocacao ureteroscopica duplo j"],
    "cateter duplo j": ["colocacao ureteroscopica duplo j"],
    "ureteroscopia": ["ureterorrenolitotripsia", "ureterolitotripsia"],
    "litotripsia": ["ureterolitotripsia", "ureterorrenolitotripsia", "nefrolitotripsia"],
    "tonsilectomia": ["amigdalectomia"],
    "amigdalectomia": ["tonsilectomia"],
    "endoscópica nasossinusal": ["sinusectomia maxilar videoendoscopia", "etmoidectomia intranasal videoendoscopia"],
    "nasossinusal": ["sinusectomia", "etmoidectomia"],
    "prostatectomia": ["prostatavesiculectomia"],
    "artroscopico": ["videoartroscopico"],
    "reparo": ["ruptura"],
    "safenectomia": ["varizes membro"],
    "varizes": ["varizes membro"],
}


def _norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    for ch in "-/(),;.:#":
        s = s.replace(ch, " ")
    return s


# chaves gravadas como o médico escreve (com acento); a busca compara sem acento
SINONIMOS = {" ".join(_norm(k).split()): v for k, v in SINONIMOS.items()}


def _data_iso(d):
    """Aceita AAAA-MM-DD ou DD/MM/AAAA. Data inválida é erro, nunca 'nada encontrado'."""
    if d is None:
        return datetime.date.today().isoformat()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.datetime.strptime(d.strip(), fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"data inválida: {d!r} (use AAAA-MM-DD ou DD/MM/AAAA)")


def _palavras(s):
    return [p for p in _norm(s).split() if p not in VAZIAS]


def _raiz(p):
    return p[:max(6, len(p) - 3)]


def _vigente(inicio, fim, hoje):
    return (not inicio or inicio <= hoje) and (not fim or fim >= hoje)


def carregar(data=None, com_vencidos=False):
    """data = dia da consulta (AAAA-MM-DD). Devolve [(codigo, termo)] vigentes nesse dia.
    Com com_vencidos=True devolve também {codigo: (inicio, fim)} dos fora de vigência."""
    data = _data_iso(data)
    vig, fora = [], {}
    with open(TABELA, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            ini, fim = r.get("start_date", ""), r.get("end_date", "")
            if _vigente(ini, fim, data):
                vig.append((r["code"], r["term"]))
            else:
                fora[r["code"]] = (ini, fim)
    return (vig, fora) if com_vencidos else vig


# palavras genéricas que o médico usa antes do nome do procedimento; ignoradas só na consulta
GENERICAS = {"correcao", "tratamento", "cirurgia", "cirurgico", "cirurgica", "retirada",
             "remocao", "procedimento", "fazer", "realizar", "reparo"}


NEGADORES = {"sem", "nao", "exceto", "excluindo", "salvo"}
# palavras que podem ficar entre o negador e o que é negado ("sem uso de vídeo")
PONTE = {"uso", "usar", "realizar", "realizacao", "fazer", "necessidade", "emprego"}


def _polaridade(s, tabela=False):
    """(afirmadas, negadas): raízes das palavras afirmadas e negadas.
    - No que foi dito (tabela=False): negam "sem", "não", "exceto", "excluindo", "salvo",
      atravessando palavras-ponte ("sem uso de vídeo"). Nega só a palavra seguinte.
    - No termo da tabela (tabela=True): só "sem" nega ("sem vídeo", "sem colangiografia").
      "não" também nega ("não hormonal", "não articulada"), exceto em "ou não" e em
      "não inclui/incluído/incluso". "Exceto" na tabela diz o que o código não cobra; não é
      variante do procedimento e não esconde o código.
    - Nos dois: "com ou sem X" e "X ou não" são neutros."""
    if tabela:
        # "exceto X", "exclui X", "não inclui X, Y": o que o código não cobra, até o fim
        # do parêntese, do trecho ou do termo; não é variante e não esconde o código
        bruto = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
        s = re.sub(r"\b(exceto|exclui\w*|excluindo|nao inclu\w*)\b[^()]*?(?=\)| - |$)", " ", bruto)
    t = " " + _norm(s) + " "
    t = t.replace(" com ou sem ", " _neutro_ ").replace(" ou nao ", " _neutro_ ")
    for x in ("inclui", "incluido", "incluida", "incluidos", "incluidas", "incluso", "inclusa"):
        t = t.replace(f" nao {x} ", " _neutro_ ")
    negadores = {"sem", "nao"} if tabela else NEGADORES
    afirm, neg, modo = set(), set(), None
    for w in t.split():
        if w == "_neutro_":
            modo = "neutro"
            continue
        if tabela and w in NEGADORES - {"sem", "nao"}:
            modo = "neutro"  # "exceto a prótese", "não inclui": o que segue não conta
            continue
        if w in negadores:
            modo = "nega"
            continue
        if w in VAZIAS or (modo and w in PONTE):
            continue
        if len(w) < 3:  # "I/T", siglas de uma letra: não entram na comparação
            modo = None if modo != "nega" else modo
            continue
        if modo == "nega":
            neg.add(_raiz(w))
        elif modo is None:
            afirm.add(_raiz(w))
        modo = None
    ambos = afirm & neg  # afirmado e negado no mesmo texto: ambíguo, não conta
    return afirm - ambos, neg - ambos


def _conflito(a, b):
    """a = o que foi dito; b = termo da tabela. True se uma palavra afirmada num é negada no outro ("com colangiografia" x
    "sem colangiografia"; "por vídeo" x "sem vídeo")."""
    af_a, ng_a = _polaridade(a)
    af_b, ng_b = _polaridade(b, tabela=True)
    casa = lambda x, y: x.startswith(y) or y.startswith(x)  # noqa: E731
    return any(casa(x, y) for x in af_a for y in ng_b) or any(casa(x, y) for x in ng_a for y in af_b)


def _nota(consulta, termo):
    """Fração das palavras da consulta presentes no termo. Se a primeira palavra (o nome do
    procedimento) não está no termo, o resultado só entra com metade ou mais das palavras e
    fica abaixo dos que têm a primeira palavra (termos TUSS que começam pela doença, como
    "Ruptura do manguito rotador - procedimento videoartroscópico")."""
    if _conflito(consulta, termo):
        return 0.0  # o termo nega o que foi dito, ou afirma o que foi negado
    q = [_raiz(p) for p in _palavras(consulta) if p not in GENERICAS]
    t = _palavras(termo)
    bate = [any(w.startswith(r) for w in t) for r in q]
    if not q:
        return 0.0
    fracao = sum(bate) / len(bate)
    if bate[0]:
        return 1.0 + fracao
    return fracao if len(q) >= 2 and fracao >= 0.5 else 0.0


def notas_termo(t, tabela):
    """{(codigo, termo): nota} para um termo, com sinônimos. Nota >= 1 = tem o nome do
    procedimento (primeira palavra); abaixo de 1 = só parte das palavras."""
    base = " ".join(_norm(t).split())
    # cada sinônimo sozinho e também todas as trocas juntas (hernioplastia -> herniorrafia
    # E laparoscópica -> videolaparoscopia na mesma frase)
    consultas = {base}
    for _ in range(3):
        novas = set()
        for c in consultas:
            for chave, sins in SINONIMOS.items():
                if " " + chave + " " in " " + c + " ":
                    for s in sins:
                        novas.add((" " + c + " ").replace(" " + chave + " ", " " + s + " ").strip())
        if novas <= consultas or len(consultas) > 200:
            break
        consultas |= novas
    notas = {}
    for c in consultas:
        for x in tabela:
            n = _nota(c, x[1])
            if n > 0:
                notas[x] = max(notas.get(x, 0), n)
    return notas


def buscar(termos, limite=30, data=None, so_nomes=False):
    """Devolve (lista [(codigo, termo)], avisos). Código exato, ou nome por raiz e sinônimo.
    so_nomes=True (termos vindos da Etapa A, escritos pela IA): termo com número é recusado,
    para que a IA nunca ponha um código na lista de candidatos."""
    tabela, fora = carregar(data, com_vencidos=True)
    saida, vistos, avisos = [], set(), []
    for t in termos:
        t = t.strip()
        if so_nomes and any(ch.isdigit() for ch in t):
            avisos.append(f'"{t}": termo com número recusado (a Etapa A só escreve nomes)')
            continue
        if t.isdigit():
            achados = [x for x in tabela if x[0] == t]
            if not achados and t in fora:
                ini, fim = fora[t]
                avisos.append(f"{t}: existe na TUSS, mas fora de vigência na data (início {ini or '-'}, fim {fim or '-'})")
            elif not achados:
                avisos.append(f"{t}: não existe na TUSS")
        else:
            notas = notas_termo(t, tabela)
            achados = sorted(notas, key=lambda x: (-notas[x], not x[0].startswith("3"),
                                                   len(x[1])))
            if not achados:
                avisos.append(f'"{t}": nenhum termo encontrado')
            elif len(achados) > limite:
                avisos.append(f'"{t}": {len(achados) - limite} resultados a mais não mostrados')
        for x in achados[:limite]:
            if x[0] not in vistos:
                vistos.add(x[0])
                saida.append(x)
    return saida, avisos


if __name__ == "__main__":
    args = sys.argv[1:]
    data, so_nomes = None, False
    while args and args[0].startswith("--"):
        a = args.pop(0)
        if a.startswith("--data="):
            data = a.split("=", 1)[1]
        elif a == "--so-nomes":
            so_nomes = True
    try:
        _data_iso(data)
    except ValueError as e:
        print("ERRO:", e)
        sys.exit(2)
    sem = [a for a in args if a.strip().startswith("SEM_INDICACAO_CIRURGICA")]
    if sem and len(sem) != len(args):
        print("ERRO: a Etapa A misturou SEM_INDICACAO_CIRURGICA com procedimentos: gerar de novo")
        sys.exit(3)
    if sem:
        print("SEM_INDICACAO_CIRURGICA: nenhuma busca feita")
        sys.exit(0)
    res, avisos = buscar(args, data=data, so_nomes=so_nomes)
    for c, t in res:
        print(f"{c} | {t}")
    for a in avisos:
        print(f"AVISO: {a}")
    if not res:
        print("não encontrado")

"""Monta, para cada caso fictício, um documento de leitura: a consulta e o pedido que sai."""
import json
import os
import re
import sys

PASTA = sys.argv[1]  # .../Solicitação cirúrgica v2/Exemplos
SAIDA = os.path.join(PASTA, "Para ler")
os.makedirs(SAIDA, exist_ok=True)

CASOS = [
    (1, "caso-1-orl", "Otorrinolaringologia"),
    (2, "caso-2-ortopedia", "Ortopedia"),
    (3, "caso-3-cirurgia-geral", "Cirurgia geral"),
    (4, "caso-4-sem-indicacao", "Sem indicação cirúrgica"),
    (5, "caso-5-urologia-pacote", "Urologia, com pacote"),
    (6, "caso-6-hernia-sem-lado", "Hérnia sem lado dito"),
]
TITULOS = {
    "REGIME": "Regime",
    "RELATORIO_CLINICO": "Relatório clínico",
    "EXAME_FISICO": "Exame físico",
    "EXAMES_DE_CONSULTORIO": "Exame de consultório",
    "EXAMES_COMPLEMENTARES": "Exames complementares",
    "JUSTIFICATIVA": "Justificativa da indicação",
    "CID": "CID",
    "PROCEDIMENTOS": "Procedimentos",
    "MATERIAIS_HOSPITAL": "Materiais e equipamentos (do hospital)",
    "OPME": "OPME",
    "FORNECEDORES": "Fornecedores",
}


def blocos(texto):
    """{NOME: conteúdo} dos blocos do caso (TRANSCRICAO:, CONDUTA: ...)."""
    out, atual = {}, None
    for l in texto.splitlines():
        m = re.match(r"^([A-Z_]+):\s*(.*)$", l)
        if m and m.group(1) in {"DATA", "HORA", "LOCAL", "MEDICO", "CADASTRO", "TRANSCRICAO",
                                "ANOTACOES", "CONDUTA", "ARQUIVOS", "PACOTE", "FORNECEDORES_PREFERIDOS"}:
            atual = m.group(1)
            out[atual] = m.group(2).strip()
        elif atual:
            out[atual] += "\n" + l
    return {k: v.strip() for k, v in out.items()}


def campos(txt):
    return dict(re.findall(r"^- ([^:]+):\s*(.+)$", txt, re.M))


def secoes(texto):
    out = []
    for parte in re.split(r"^## ", texto, flags=re.M)[1:]:
        cab, _, corpo = parte.partition("\n")
        out.append((cab.strip(), corpo.strip()))
    return out


def tabela(corpo):
    linhas = [l for l in corpo.splitlines() if l.startswith("|")]
    return [[c.strip() for c in l.strip("|").split("|")] for l in linhas[2:]]


def fala(transc):
    out = []
    for l in transc.splitlines():
        m = re.match(r"^(Médico|Paciente):\s*(.*)$", l)
        out.append(f"**{m.group(1)}:** {m.group(2)}" if m else l)
    return "\n\n".join(out)


for n, base, esp in CASOS:
    caso = open(os.path.join(PASTA, base + ".md"), encoding="utf-8").read()
    b = blocos(caso)
    med, pac = campos(b.get("MEDICO", "")), campos(b.get("CADASTRO", ""))
    d = [f"# Caso {n} · {esp}", "",
         "*Caso fictício de teste. Nenhum dado é de paciente real.*", "",
         "## 1. A consulta (o que a Monet recebe)", "",
         "### Transcrição", "", fala(b.get("TRANSCRICAO", "")), ""]
    for k, t in [("ANOTACOES", "Anotações do médico"), ("CONDUTA", "Conduta"),
                 ("ARQUIVOS", "Arquivos anexados"), ("PACOTE", "Pacote do médico")]:
        v = b.get(k, "")
        if v and not v.startswith("(nenhum"):
            d += [f"### {t}", "", v.replace("\n- ", "\n\n- ").replace("\n  - ", "\n    - "), ""]

    d += ["## 2. O pedido que sai (como o médico vê antes de assinar)", ""]
    saida = os.path.join(PASTA, base.split("-")[0] + "-" + base.split("-")[1] + "-saida.md")
    if not os.path.exists(saida):
        d += ["> **Nenhuma cirurgia indicada nesta consulta.**", "",
              "A primeira leitura não encontrou cirurgia indicada; a Monet não monta pedido. "
              "O médico pode abrir a folha e preencher à mão, se quiser.", ""]
    else:
        s = secoes(open(saida, encoding="utf-8").read())
        avisos = ""
        d += [f"**{med.get('Nome', '')}** · {med.get('Especialidade', '')} · {med.get('CRM', '')} · "
              f"RQE {med.get('RQE', '')}  ", f"{med.get('Endereço', '')}", "",
              "### SOLICITAÇÃO DE PROCEDIMENTO CIRÚRGICO", "",
              f"**Paciente:** {pac.get('Nome', '')} · nascimento {pac.get('Nascimento', '')} · "
              f"CPF {pac.get('CPF', '')}  ", f"**Convênio:** {pac.get('Convênio', '')} · "
              f"carteirinha {pac.get('Carteirinha', '')}", ""]
        for cab, corpo in s:
            nome, _, comp = cab.partition(":")
            if nome == "AVISOS":
                avisos = corpo
                continue
            titulo = TITULOS.get(nome, nome.title()) + (f": {comp.strip()}" if comp.strip() else "")
            d += [f"#### {titulo}", ""]
            if nome == "PROCEDIMENTOS":
                d += ["| Código | Procedimento | Qtd | Lado | Situação |", "|----------|----------------------------------------|----|------------|------------|"]
                for r in tabela(corpo):
                    cod, termo, qtd, lado, princ, origem, conf = (r + [""] * 7)[:7]
                    sit = "conferido" if conf == "sim" else "⚠ a conferir"
                    termo = termo + (" **(principal)**" if princ == "sim" else "")
                    d.append(f"| {cod} | {termo} | {qtd} | {lado} | {sit} |")
                d.append("")
            elif nome == "CID":
                d += [", ".join(l.strip() for l in corpo.splitlines() if l.strip()), ""]
            elif nome == "FORNECEDORES":
                d += [" · ".join(l.strip("- ").strip() for l in corpo.splitlines() if l.strip()), ""]
            elif nome == "OPME":
                d += [re.sub(r"^\|---\|.*$", "|--------------------|----|----------------------------|------------|------------|------------|", corpo, flags=re.M), ""]
            else:
                d += [corpo, ""]
        d += ["À disposição da auditoria médica.", "",
              f"{b.get('LOCAL', '')}, {b.get('DATA', '')}, {b.get('HORA', '')}.", "",
              "______________________________", "",
              f"**{med.get('Nome', '')}**  ", f"**{med.get('CRM', '')} · RQE {med.get('RQE', '')}**", ""]
        d += ["## 3. O que aparece só na tela (não vai para o PDF)", "",
              "*⚠ = código sugerido pela Monet, que o médico precisa conferir antes de emitir. "
              "Campos `[A CONFIRMAR]` ficam em amarelo.*", "", "### Avisos", "", avisos, ""]
        c = os.path.join(PASTA, base.split("-")[0] + "-" + base.split("-")[1] + "-etapaC.txt")
        if os.path.exists(c):
            d += ["### Segunda leitura (trechos destacados em amarelo)", ""]
            linhas = [l for l in open(c, encoding="utf-8").read().splitlines()
                      if l.strip() and l.strip() not in ("FIM_SEGUNDA_LEITURA",)]
            if linhas == ["SEM_DIVERGENCIA"]:
                d += ["Nenhum trecho destacado: todas as frases têm fonte na consulta.", ""]
            for l in linhas:
                if l.strip().startswith("{"):
                    o = json.loads(l)
                    d += [f"- **{TITULOS.get(o['secao'], o['secao'])}:** \"{o['trecho']}\"  ",
                          f"  {o['problema']}", ""]
    nome = f"Caso {n} - {esp.split(',')[0]}"
    open(os.path.join(SAIDA, nome + ".md"), "w", encoding="utf-8").write("\n".join(d).rstrip() + "\n")
    print(nome)

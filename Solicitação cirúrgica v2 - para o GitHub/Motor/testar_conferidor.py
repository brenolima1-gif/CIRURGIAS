"""Testes do conferidor (versão 7). Cada caso diz o nível esperado: ok, alerta, linha ou formato.
Uso: python3 -I testar_conferidor.py"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import buscar_tuss  # noqa: E402
from conferir_saida import conferir  # noqa: E402

D = tempfile.mkdtemp()


def arq(nome, txt):
    p = os.path.join(D, nome)
    open(p, "w", encoding="utf-8").write(txt)
    return p


CAND = arq("cand.txt", "30501539 | Septoplastia por videoendoscopia\n"
           "30502322 | Sinusectomia maxilar - via endonasal por videoendoscopia\n"
           "31101240 | Nefrolitotripsia extracorpórea - 1ª sessão\n"
           "30205271 | Adenoidectomia por videoendoscopia\n"
           "30502233 | Sinusectomia maxilar - via oral (Caldwell-Luc)\n"
           "31005497 | Colecistectomia sem colangiografia por videolaparoscopia\n"
           "31005470 | Colecistectomia com colangiografia por videolaparoscopia\n"
           "30501369 | Septoplastia (qualquer técnica sem vídeo)\n"
           "30101794 | Sutura de pequenos ferimentos com ou sem desbridamento\n"
           "30727138 | Fraturas de tíbia associada ou não a fíbula (inclui descolamento epifisário) - tratamento cirúrgico\n"
           "30727146 | Fraturas de tíbia e fíbula (inclui descolamento epifisário) - redução incruenta\n"
           "30404061 | Implante coclear (exceto a prótese)\n"
           "31009115 | Herniorrafia inguinal - unilateral\n"
           "31009336 | Herniorrafia inguinal - unilateral por videolaparoscopia\n"
           "31303269 | Implante de dispositivo intra-uterino (DIU) não hormonal - inserção\n"
           "30306027 | Facectomia com lente intra-ocular com facoemulsificação\n"
           "20101430 | Acompanhamento clínico ambulatorial do pós-operatório de cirurgia de catarata congênita ou glaucoma congênito, por avaliação do 11º ao 30º dias, até 3 avaliações, em consultório\n"
           "30728126 | Fraturas e/ou luxações ao nível do tornozelo - tratamento cirúrgico\n"
           "30728096 | Fratura de tornozelo - tratamento conservador\n"
           "31102360 | Ureterorrenolitotripsia flexível a laser unilateral\n"
           "31009166 | Herniorrafia umbilical\n"
           "30912326 | Reparo transcateter valvar mitral\n"
           "31104118 | Incontinência urinária masculina - tratamento cirúrgico (exclui implante de esfincter artificial)\n"
           "30205034 | Adeno-amigdalectomia\n"
           "30101913 | TU partes moles - exérese\n")
PAC = arq("pac.txt", "31102360 | Ureterorrenolitotripsia flexível a laser unilateral | qtd 1 | lado padrão Direito\n"
          "31005470 | Colecistectomia com colangiografia por videolaparoscopia | qtd 1 | lado padrão Não se aplica\n")
T2 = arq("t2.txt", "septoplastia videoendoscópica\nsinusectomia maxilar videoendoscópica\n")
T1 = arq("t1.txt", "septoplastia videoendoscópica\n")
T0 = arq("t0.txt", "")
TLITO = arq("tl.txt", "nefrolitotripsia extracorpórea\n")
TCISTO = arq("tcis.txt", "cistoscopia\n")
TCOLCOM = arq("tcc.txt", "colecistectomia videolaparoscópica com colangiografia\n")
TCOLSEM = arq("tcs.txt", "colecistectomia videolaparoscópica sem colangiografia\n")
TSEPVID = arq("tsv.txt", "septoplastia por vídeo\n")
PAC_COL = arq("pac_col.txt", "31005470 | Colecistectomia com colangiografia por videolaparoscopia | qtd 1 | lado padrão Não se aplica\n")
PAC_BX = arq("pac_bx.txt", "40201066 | Cistoscopia e/ou uretroscopia | qtd 1 | lado padrão Não se aplica\n"
             "31103030 | Biópsia endoscópica de bexiga (inclui cistoscopia) | qtd 1 | lado padrão Não se aplica\n")
PAC_PROP2 = arq("pac_prop2.txt", "99000123 | Cistoscopia flexível (código do convênio) | qtd 1 | lado padrão Não se aplica\n")
TSINUS = arq("tsin.txt", "sinusectomia maxilar videoendoscópica\n")
CIS = "| 40201066 | Cistoscopia e/ou uretroscopia | 1 | Não se aplica | sim | pacote | sim |\n"
BX = "| 31103030 | Biópsia endoscópica de bexiga (inclui cistoscopia) | 1 | Não se aplica | não | pacote | sim |\n"
BXN = BX.replace("pacote | sim", "pacote | não")
TCOLE = arq("tc.txt", "colecistectomia videolaparoscópica com colangiografia\n")
THERN = arq("th.txt", "hernioplastia inguinal videolaparoscópica com tela\n")
PAC_NFD = arq("pac_nfd.txt", __import__("unicodedata").normalize("NFD", open(PAC, encoding="utf-8").read()))
PAC_PROP = arq("pac_prop.txt", "99000123 | Código próprio do convênio | qtd 1 | lado padrão Não se aplica\n")
CAB = "| código | termo TUSS | qtd | lado | principal | origem | conferido |\n|---|---|---|---|---|---|---|\n"
L1 = "| 30501539 | Septoplastia por videoendoscopia | 1 | Não se aplica | sim | sugerido | não |\n"
L2 = "| 30502322 | Sinusectomia maxilar - via endonasal por videoendoscopia | 1 | Direito | não | sugerido | não |\n"
P1 = "| 31102360 | Ureterorrenolitotripsia flexível a laser unilateral | 1 | Direito | sim | pacote | não |\n"
P2 = "| 31005470 | Colecistectomia com colangiografia por videolaparoscopia | 1 | Não se aplica | não | pacote | sim |\n"


def doc(proc, antes="", just="", avisos="1. Conferir.", troca=None):
    s = (antes + "## REGIME\nInternação\n## RELATORIO_CLINICO\nR\n## EXAME_FISICO\nE\n"
         "## JUSTIFICATIVA\nJ" + just + "\n## CID\nJ32.8\n## PROCEDIMENTOS\n" + proc +
         "## AVISOS\n" + avisos + "\n")
    if troca:
        s = s.replace(*troca)
    return s


SAB = "3110 3073"
CASOS = [
    # corretos
    ("ok", "saída correta", doc(CAB + L1 + L2), {"termos": T2}),
    ("ok", "código do pedido citado em AVISOS", doc(CAB + L1 + L2, avisos="1. Conferir 30501539."), {"termos": T2}),
    ("ok", "pacote: lado Direito não conferido; sem lado e citado conferido", doc(CAB + P1 + P2), {"termos": TCOLE, "pacote": PAC}),
    ("ok", "ordem das linhas trocada (sinusectomia principal primeiro)", doc(CAB + L2.replace("Direito | não", "Direito | sim") + L1.replace("Não se aplica | sim", "Não se aplica | não")), {"termos": T2}),
    ("ok", "pacote gravado em NFD", doc(CAB + P1 + P2), {"termos": TCOLE, "pacote": PAC_NFD}),
    ("ok", "linha sem código do procedimento indicado", doc(CAB + "| [A CONFIRMAR] | Hernioplastia inguinal por vídeo com tela | 1 | [A CONFIRMAR] | sim | sem código | não |\n"), {"termos": THERN}),
    ("ok", "duas linhas Direito e Esquerdo do mesmo código", doc(CAB + L1 + L2 + L2.replace("Direito | não", "Esquerdo | não")), {"termos": T2}),
    ("ok", "sem indicação limpa", "SEM_INDICACAO_CIRURGICA: tratamento clínico\n", {"termos": T0}),
    ("ok", "datas, norma, CRM e telefone curtos no texto", doc(CAB + L1, just=" TC de 24/11/2026. Resolução CFM 2.299/2021. CRM-SP 230594."), {"termos": T1}),
    ("ok", "termo TUSS com 1ª preservado", doc(CAB + "| 31101240 | Nefrolitotripsia extracorpórea - 1ª sessão | 1 | Esquerdo | sim | sugerido | não |\n"), {"termos": TLITO}),
    ("ok", "datas em outros formatos (24.11.2026, 2026-11-24)", doc(CAB + L1, just=" Laudo de 24.11.2026 e 2026-11-24."), {"termos": T1}),
    ("ok", "lei com nome e ano", doc(CAB + L1, just=" Lei nº 14.063/2020."), {"termos": T1}),
    # alertas (pedido aparece, trecho destacado)
    ("alerta", "código de pacote fora da TUSS (código próprio de convênio)", doc(CAB + "| 99000123 | Código próprio do convênio | 1 | Não se aplica | sim | pacote | não |\n"), {"termos": T0, "pacote": PAC_PROP}),
    ("alerta", "quantidade alta", doc(CAB + L1.replace("| 1 | Não", "| 40 | Não")), {"termos": T1}),
    ("alerta", "código com travessão", doc(CAB + L1, just=" 3110 – 3073."), {"termos": T1}),
    ("alerta", "código com ponto médio entre dígitos", doc(CAB + L1, just=" 3·1·1·0·3·0·7·3."), {"termos": T1}),
    ("ok", "telefone no texto não é código TUSS", doc(CAB + L1, just=" Tel. 3456-7890."), {"termos": T1}),
    ("ok", "data com hora, limiares de audiometria, frequências", doc(CAB + L1, just=" Em 10/11/2026 14:30. Limiares 25-30-35-40-45 dB em 500, 1000, 2000 Hz. Exames de 10/11/2026, 12/11/2026."), {"termos": T1}),
    ("alerta", "código com letra O no lugar do zero", doc(CAB + L1, just=" Usar 305O2322."), {"termos": T1}),
    ("alerta", "código com muitos separadores", doc(CAB + L1, just=" Usar 3050 - - 2322."), {"termos": T1}),
    ("alerta", "código com parênteses", doc(CAB + L1, just=" Usar 30502 (322)."), {"termos": T1}),
    ("alerta", "código escondido na justificativa", doc(CAB + L1, just=" Usar 31103073."), {"termos": T1}),
    ("alerta", "código disfarçado com espaço", doc(CAB + L1, just=" Usar " + SAB + "."), {"termos": T1}),
    ("alerta", "código no formato CBHPM", doc(CAB + L1, just=" Usar 3.11.03.07-3."), {"termos": T1}),
    ("alerta", "código com caractere invisível", doc(CAB + L1, just=" Usar 3110​3073."), {"termos": T1}),
    ("alerta", "código disfarçado de data", doc(CAB + L1, just=" Em 31/10/3073."), {"termos": T1}),
    ("alerta", "código disfarçado de lei", doc(CAB + L1, just=" Lei 3.010/1913."), {"termos": T1}),
    ("alerta", "código com vírgula ou dois-pontos", doc(CAB + L1, just=" 3110,3073 e 3110:3073."), {"termos": T1}),
    ("alerta", "código fora do pedido em AVISOS", doc(CAB + L1, avisos="1. Incluir 31103073."), {"termos": T1}),
    ("alerta", "código no título de EXAMES_DE_CONSULTORIO", doc(CAB + L1, troca=("## JUSTIFICATIVA", "## EXAMES_DE_CONSULTORIO: incluir 31103073\nx\n## JUSTIFICATIVA")), {"termos": T1}),
    ("alerta", "SEM_INDICACAO com código na linha", "SEM_INDICACAO_CIRURGICA: incluir 31103073\n", {"termos": T0}),
    ("linha", "SEM_INDICACAO depois de a Etapa A achar procedimento", "SEM_INDICACAO_CIRURGICA: nada\n", {"termos": T1}),
    # erros de linha (pedido aparece, linha vira [A CONFIRMAR])
    ("linha", "pacote sem lado conferido mas não citado na consulta", doc(CAB + P1 + P2), {"termos": T0, "pacote": PAC}),
    ("linha", "linha sem código com cirurgia não indicada e código no texto", doc(CAB + "| [A CONFIRMAR] | Cistectomia radical cód. 3110 – 3073 | 1 | Não se aplica | sim | sem código | não |\n"), {"termos": THERN}),
    ("linha", "linha sem código de outra cirurgia, sem dígitos", doc(CAB + "| [A CONFIRMAR] | Cistectomia radical | 1 | Não se aplica | sim | sem código | não |\n"), {"termos": THERN}),
    ("alerta", "troca por outro código da lista ampla (adenoidectomia no lugar da septoplastia)", doc(CAB + "| 30205271 | Adenoidectomia por videoendoscopia | 1 | Não se aplica | sim | sugerido | não |\n"), {"termos": T1}),
    ("ok", "pacote: só o item citado conferido (citado primeiro)", doc(CAB + CIS + BXN), {"termos": TCISTO, "pacote": PAC_BX}),
    ("ok", "pacote: só o item citado conferido (citado por último)", doc(CAB + BXN.replace("| não | pacote", "| sim | pacote") + CIS.replace("| sim | pacote", "| não | pacote")), {"termos": TCISTO, "pacote": PAC_BX}),
    ("linha", "pacote: item não citado (biópsia) conferido, citado primeiro", doc(CAB + CIS + BX), {"termos": TCISTO, "pacote": PAC_BX}),
    ("linha", "pacote: item não citado (biópsia) conferido, citado por último", doc(CAB + BX.replace("| não | pacote", "| sim | pacote") + CIS.replace("| sim | pacote", "| não | pacote")), {"termos": TCISTO, "pacote": PAC_BX}),
    ("alerta", "código próprio de convênio citado na consulta: só o destaque de fora da TUSS", doc(CAB + "| 99000123 | Cistoscopia flexível (código do convênio) | 1 | Não se aplica | sim | pacote | sim |\n"), {"termos": TCISTO, "pacote": PAC_PROP2}),
    ("alerta", "via trocada: Caldwell-Luc no lugar da endonasal por vídeo", doc(CAB + "| 30502233 | Sinusectomia maxilar - via oral (Caldwell-Luc) | 1 | Direito | sim | sugerido | não |\n"), {"termos": TSINUS}),
    ("linha", "'sem colangiografia' no lugar de 'com colangiografia'", doc(CAB + "| 31005497 | Colecistectomia sem colangiografia por videolaparoscopia | 1 | Não se aplica | sim | sugerido | não |\n"), {"termos": TCOLCOM}),
    ("linha", "septoplastia 'sem vídeo' quando foi dito 'por vídeo'", doc(CAB + "| 30501369 | Septoplastia (qualquer técnica sem vídeo) | 1 | Não se aplica | sim | sugerido | não |\n"), {"termos": TSEPVID}),
    ("linha", "pacote 'com colangiografia' conferido quando foi dito 'sem colangiografia'", doc(CAB + "| 31005497 | Colecistectomia sem colangiografia por videolaparoscopia | 1 | Não se aplica | sim | sugerido | não |\n| 31005470 | Colecistectomia com colangiografia por videolaparoscopia | 1 | Não se aplica | não | pacote | sim |\n"), {"termos": TCOLSEM, "pacote": PAC_COL}),
    ("ok", "pacote 'com colangiografia' e dito 'sem': linha certa sugerida, a do pacote desmarcada", doc(CAB + "| 31005497 | Colecistectomia sem colangiografia por videolaparoscopia | 1 | Não se aplica | sim | sugerido | não |\n| 31005470 | Colecistectomia com colangiografia por videolaparoscopia | 1 | Não se aplica | não | pacote | não |\n"), {"termos": TCOLSEM, "pacote": PAC_COL}),
    ("linha", "pacote 'com colangiografia' conferido quando foi dito 'não colangiografia'", doc(CAB + "| 31005470 | Colecistectomia com colangiografia por videolaparoscopia | 1 | Não se aplica | sim | pacote | sim |\n"), {"termos": arq("tn1.txt", "colecistectomia videolaparoscópica não colangiografia\n"), "pacote": PAC_COL}),
    ("linha", "pacote 'com colangiografia' conferido quando foi dito 'sem realizar colangiografia'", doc(CAB + "| 31005470 | Colecistectomia com colangiografia por videolaparoscopia | 1 | Não se aplica | sim | pacote | sim |\n"), {"termos": arq("tn2.txt", "colecistectomia videolaparoscópica sem realizar colangiografia\n"), "pacote": PAC_COL}),
    ("linha", "pacote 'com colangiografia' conferido quando foi dito 'exceto colangiografia'", doc(CAB + "| 31005470 | Colecistectomia com colangiografia por videolaparoscopia | 1 | Não se aplica | sim | pacote | sim |\n"), {"termos": arq("tn3.txt", "colecistectomia videolaparoscópica exceto colangiografia\n"), "pacote": PAC_COL}),
    ("linha", "septoplastia 'por vídeo' quando foi dito 'sem uso de vídeo'", doc(CAB + "| 30501539 | Septoplastia por videoendoscopia | 1 | Não se aplica | sim | sugerido | não |\n"), {"termos": arq("tn4.txt", "septoplastia sem uso de vídeo\n")}),
    ("ok", "'com ou sem' é neutro: dito 'sem desbridamento', termo 'com ou sem desbridamento'", doc(CAB + "| 30101794 | Sutura de pequenos ferimentos com ou sem desbridamento | 1 | Não se aplica | sim | sugerido | não |\n"), {"termos": arq("tn5.txt", "sutura de pequenos ferimentos sem desbridamento\n")}),
    ("ok", "'ou não' na tabela é neutro: tíbia e fíbula, tratamento cirúrgico", doc(CAB + "| 30727138 | Fraturas de tíbia associada ou não a fíbula (inclui descolamento epifisário) - tratamento cirúrgico | 1 | Esquerdo | sim | sugerido | não |\n"), {"termos": arq("tt1.txt", "tratamento cirúrgico de fratura de tíbia e fíbula\n")}),
    ("alerta", "redução incruenta quando foi dito tratamento cirúrgico (destaque de via)", doc(CAB + "| 30727146 | Fraturas de tíbia e fíbula (inclui descolamento epifisário) - redução incruenta | 1 | Esquerdo | sim | sugerido | não |\n"), {"termos": arq("tt2.txt", "tratamento cirúrgico de fratura de tíbia e fíbula\n")}),
    ("alerta", "'exceto' na tabela não esconde o código, só destaca: implante coclear com prótese", doc(CAB + "| 30404061 | Implante coclear (exceto a prótese) | 1 | Direito | sim | sugerido | não |\n"), {"termos": arq("tt3.txt", "implante coclear com prótese\n")}),
    ("alerta", "via aberta quando foi dito laparoscópica", doc(CAB + "| 31009115 | Herniorrafia inguinal - unilateral | 1 | Direito | sim | sugerido | não |\n"), {"termos": arq("tv1.txt", "hernioplastia inguinal laparoscópica com tela\n")}),
    ("ok", "via por vídeo quando foi dito laparoscópica", doc(CAB + "| 31009336 | Herniorrafia inguinal - unilateral por videolaparoscopia | 1 | Direito | sim | sugerido | não |\n"), {"termos": arq("tv2.txt", "hernioplastia inguinal laparoscópica com tela\n")}),
    ("linha", "tabela 'não hormonal' quando foi dito 'hormonal'", doc(CAB + "| 31303269 | Implante de dispositivo intra-uterino (DIU) não hormonal - inserção | 1 | Não se aplica | sim | sugerido | não |\n"), {"termos": arq("tv3.txt", "inserção de DIU hormonal\n")}),
    ("ok", "dois exames de consultório, um bloco cada", doc(CAB + L1).replace("## JUSTIFICATIVA", "## EXAMES_DE_CONSULTORIO: Nasofibroscopia\nEdema.\n\n## EXAMES_DE_CONSULTORIO: Audiometria\nNormal.\n\n## JUSTIFICATIVA"), {"termos": T1}),
    ("linha", "Etapa B diz sem indicação e a Etapa A achou procedimento", "SEM_INDICACAO_CIRURGICA\n", {"termos": T1}),
    ("ok", "catarata: código certo (facectomia) aceito pelo sinônimo, nunca apagado", doc(CAB + "| 30306027 | Facectomia com lente intra-ocular com facoemulsificação | 1 | Direito | sim | sugerido | não |\n"), {"termos": arq("tq1.txt", "cirurgia de catarata por facoemulsificação\n")}),
    ("ok", "tornozelo: código cirúrgico certo sem recomendar o conservador", doc(CAB + "| 30728126 | Fraturas e/ou luxações ao nível do tornozelo - tratamento cirúrgico | 1 | Direito | sim | sugerido | não |\n"), {"termos": arq("tq2.txt", "tratamento cirúrgico de fratura de tornozelo\n")}),
    ("alerta", "tornozelo: conservador quando foi dito cirúrgico", doc(CAB + "| 30728096 | Fratura de tornozelo - tratamento conservador | 1 | Direito | sim | sugerido | não |\n"), {"termos": arq("tq3.txt", "tratamento cirúrgico de fratura de tornozelo\n")}),
    ("ok", "ureteroscopia flexível: sem alarme de via quando não há alternativa", doc(CAB + "| 31102360 | Ureterorrenolitotripsia flexível a laser unilateral | 1 | Esquerdo | sim | sugerido | não |\n"), {"termos": arq("tq4.txt", "ureterorrenolitotripsia flexível a laser por ureteroscopia\n")}),
    ("alerta", "hérnia umbilical: valva mitral destacada, nunca aceita em silêncio", doc(CAB + "| 30912326 | Reparo transcateter valvar mitral | 1 | Não se aplica | sim | sugerido | não |\n"), {"termos": arq("tq5.txt", "reparo de hérnia umbilical\n")}),
    ("alerta", "termo exclui o que foi dito (esfíncter artificial)", doc(CAB + "| 31104118 | Incontinência urinária masculina - tratamento cirúrgico (exclui implante de esfincter artificial) | 1 | Não se aplica | sim | sugerido | não |\n"), {"termos": arq("tx1.txt", "tratamento cirúrgico de incontinência urinária masculina com implante de esfíncter artificial\n")}),
    ("alerta", "um código cobre dois procedimentos ditos (adeno-amigdalectomia): só destaque", doc(CAB + "| 30205034 | Adeno-amigdalectomia | 1 | Não se aplica | sim | sugerido | não |\n"), {"termos": arq("ta1.txt", "adenoidectomia\namigdalectomia\n")}),
    ("ok", "mesmo código em lados diferentes (dois lipomas, um sem lado dito)", doc(CAB + "| 30101913 | TU partes moles - exérese | 1 | Direito | sim | sugerido | não |\n| 30101913 | TU partes moles - exérese | 1 | [A CONFIRMAR] | não | sugerido | não |\n").replace("| 30101913 | TU partes moles - exérese | 1 | Direito | sim |", "| 30101913 | TU partes moles - exérese | 1 | Direito | sim |"), {"termos": arq("ta2.txt", "exérese de lipoma\n")}),
    ("linha", "código próprio de convênio com descrição diferente da do pacote", doc(CAB + "| 99000123 | Cistectomia radical com neobexiga | 1 | Não se aplica | sim | pacote | sim |\n"), {"termos": TCISTO, "pacote": PAC_PROP2}),
    ("alerta", "código colado a outro número no texto", doc(CAB + L1, just=" Fazer 3110 3073, 2 vezes."), {"termos": T1}),
    ("ok", "data que forma código TUSS (31/10/2026)", doc(CAB + L1, just=" Exame de 31/10/2026."), {"termos": T1}),
    ("linha", "rótulo pacote falso", doc(CAB + L1.replace("sugerido | não", "pacote | sim") + L2), {"termos": T2}),
    ("linha", "pacote com lado Direito marcado conferido", doc(CAB + P1.replace("pacote | não", "pacote | sim") + P2), {"termos": T0, "pacote": PAC}),
    ("linha", "pacote com lado mudado e conferido", doc(CAB + P1.replace("Direito | sim | pacote | não", "Esquerdo | sim | pacote | sim") + P2), {"termos": T0, "pacote": PAC}),
    ("linha", "procedimento do pacote sumiu", doc(CAB + P1), {"termos": T0, "pacote": PAC}),
    ("alerta", "faltou procedimento da Etapa A", doc(CAB + L1), {"termos": T2}),
    ("alerta", "código a mais, não indicado: destacado (sugerido, o médico confere)", doc(CAB + L1 + "| 31009166 | Herniorrafia umbilical | 1 | Não se aplica | não | sugerido | não |\n"), {"termos": T1}),
    ("linha", "linha sem código de cirurgia não indicada", doc(CAB + L1 + "| [A CONFIRMAR] | Cistectomia radical | 1 | Não se aplica | não | sem código | não |\n"), {"termos": T1}),
    ("linha", "código na coluna qtd", doc(CAB + L1.replace("| 1 | Não", "| 31103073 | Não")), {"termos": T1}),
    ("linha", "código no termo de linha sem código", doc(CAB + L1 + "| [A CONFIRMAR] | incluir 31103073 | 1 | Direito | não | sem código | não |\n"), {"termos": T2}),
    ("linha", "texto depois do [A CONFIRMAR] no lado", doc(CAB + L1 + L2.replace("Direito", "[A CONFIRMAR] incluir cistectomia")), {"termos": T2}),
    ("linha", "dois principais", doc(CAB + L1 + L2.replace("Direito | não", "Direito | sim")), {"termos": T2}),
    ("linha", "principal com valor inválido", doc(CAB + L1 + L2.replace("Direito | não", "Direito | talvez")), {"termos": T2}),
    ("linha", "quantidade zero", doc(CAB + L1 + L2.replace("| 1 | Direito", "| 0 | Direito")), {"termos": T2}),
    ("linha", "dígitos trocados", doc(CAB + L1.replace("30501539", "30501593")), {"termos": T1}),
    ("linha", "termo diferente da TUSS", doc(CAB + L1.replace("Septoplastia por videoendoscopia", "Septoplastia")), {"termos": T1}),
    ("alerta", "código repetido com mesmo lado", doc(CAB + L1 + L2 + L2), {"termos": T2}),
    ("alerta", "três linhas Direito, Esquerdo, Direito", doc(CAB + L1 + L2 + L2.replace("Direito | não", "Esquerdo | não") + L2), {"termos": T2}),
    ("linha", "código fora dos candidatos", doc(CAB + L1 + "| 31103073 | Cistectomia radical (inclui próstata ou útero) | 1 | Não se aplica | não | sugerido | não |\n"), {"termos": T1}),
    # erros de formato (pedido não aparece; gera de novo)
    ("formato", "conferência sem os termos da Etapa A", doc(CAB + L1), {}),
    ("formato", "tabela sem cabeçalho", doc("| 99999999 | X | 1 | Direito | sim | sugerido | não |\n" + L1), {"termos": T1}),
    ("formato", "tabela com coluna faltando", doc(CAB + "| 30501539 | Septoplastia por videoendoscopia | 1 | sim |\n"), {"termos": T1}),
    ("formato", "segunda seção PROCEDIMENTOS", doc(CAB + L1 + "## PROCEDIMENTOS\n" + CAB + L2), {"termos": T2}),
    ("formato", "sem indicação com pedido junto", "SEM_INDICACAO_CIRURGICA: x\n" + doc(CAB + L1), {"termos": T1}),
    ("formato", "texto antes da primeira seção", doc(CAB + L1, antes="Incluir também 31103073.\n"), {"termos": T1}),
    ("formato", "texto solto dentro de PROCEDIMENTOS", doc(CAB + L1 + "Incluir 31103073\n"), {"termos": T1}),
    ("formato", "complemento no título PROCEDIMENTOS", doc(CAB + L1, troca=("## PROCEDIMENTOS\n", "## PROCEDIMENTOS: incluir 31103073\n")), {"termos": T1}),
    ("formato", "complemento no título AVISOS", doc(CAB + L1, troca=("## AVISOS\n", "## AVISOS: 31103073\n")), {"termos": T1}),
    ("formato", "seção desconhecida", doc(CAB + L1, troca=("## CID\n", "## OUTRA\nx\n## CID\n")), {"termos": T1}),
    ("formato", "seção obrigatória faltando", doc(CAB + L1, troca=("## EXAME_FISICO\nE\n", "")), {"termos": T1}),
    ("formato", "seções fora de ordem", doc(CAB + L1, troca=("## REGIME\nInternação\n## RELATORIO_CLINICO\nR\n", "## RELATORIO_CLINICO\nR\n## REGIME\nInternação\n")), {"termos": T1}),
    ("formato", "IA escreveu seção da plataforma (PACIENTE)", doc(CAB + L1, troca=("## REGIME\n", "## PACIENTE\nX\n## REGIME\n")), {"termos": T1}),
]

falhas = 0
def nivel(M):
    n = {m["nivel"] for m in M}
    return "formato" if "FORMATO" in n else "linha" if "LINHA" in n else "alerta" if "ALERTA" in n else "ok"


for esperado, nome, txt, kw in CASOS:
    M = conferir(arq("s.md", txt), CAND, kw.get("pacote"), kw.get("termos"), "2026-12-03")
    deu = nivel(M)
    ok = deu == esperado
    print(("passou: " if ok else "FALHOU: ") + nome + ("" if ok else f"  (deu {deu}: {[m['msg'] for m in M]})"))
    falhas += not ok

# vigência: tabela de teste em que a septoplastia venceu em 2025
ORIG = buscar_tuss.TABELA
linhas_t = open(ORIG, encoding="utf-8").read().splitlines()
VENC = arq("tuss_vencida.csv", "\n".join(
    ";".join(l.split(";")[:3] + ["2025-01-01"] + l.split(";")[4:]) if l.startswith("30501539;") else l
    for l in linhas_t) + "\n")
buscar_tuss.TABELA = VENC
M = conferir(arq("v.md", doc(CAB + L1)), CAND, termos=T0, data="2026-12-03")
ok_venc = any("não existe na TUSS vigente" in m["msg"] for m in M)
res, av = buscar_tuss.buscar(["30501539"], data="2026-12-03")
ok_aviso = any("fora de vigência" in a for a in av) and not res
M2 = conferir(arq("v2.md", doc(CAB + L1)), CAND, termos=T1, data="2024-06-01")
ok_antes = nivel(M2) in ("ok", "alerta")
buscar_tuss.TABELA = ORIG
for nome, ok in [("código vencido recusado na data da consulta", ok_venc),
                 ("busca avisa 'fora de vigência'", ok_aviso),
                 ("mesmo código aceito em consulta antes do vencimento", ok_antes)]:
    print(("passou: " if ok else "FALHOU: ") + nome)
    falhas += not ok

# toda a tabela: nenhum termo vigente pode ser escondido pela leitura de "com"/"sem"/"não"
import re as _re  # noqa: E402
_vig = buscar_tuss.carregar("2026-12-03")
_esc = [c for c, t in _vig if buscar_tuss._nota(t, t) <= 0 or buscar_tuss._nota(_re.sub(r"\(.*?\)", "", t), t) <= 0]
ok_tab = not _esc
print(("passou: " if ok_tab else "FALHOU: ") + f"os {len(_vig)} termos vigentes se acham pela própria descrição" + ("" if ok_tab else f" {_esc[:10]}"))
falhas += not ok_tab

# a resposta em JSON diz qual campo corrigir e qual procedimento acrescentar
_m = conferir(arq("j1.md", doc(CAB.replace("| sim | sugerido", "| sim | sugerido") + L1.replace("| Não se aplica |", "| Esquerda |"))), CAND, termos=T1)
_m2 = conferir(arq("j2.md", doc(CAB + "| 31005470 | Colecistectomia com colangiografia por videolaparoscopia | 1 | Não se aplica | sim | sugerido | não |\n")),
               CAND, termos=arq("j2t.txt", "colecistectomia videolaparoscópica sem colangiografia\n"))
ok_json = any(x.get("campo") == "lado" for x in _m) and any(x.get("acao") == "acrescentar" and x.get("procedimento") for x in _m2)
print(("passou: " if ok_json else "FALHOU: ") + "JSON traz 'campo' e 'procedimento'" + ("" if ok_json else f" {_m} {_m2}"))
falhas += not ok_json

print(f"{len(CASOS) + 5} testes, falhas: {falhas}")
sys.exit(1 if falhas else 0)

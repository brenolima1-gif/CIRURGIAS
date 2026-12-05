# Solicitação cirúrgica automática na Monet: desenho da funcionalidade

Versão 2.1 · 03/12/2026 (aprovada em 02/12; ajustes de 03/12 após testes e auditoria; OPME pela digitação, pedidos anteriores e "Ver relacionados" a pedido do Dr. Breno, 03/12) · Dr. Breno Lima de Almeida, para Júlio Andrade (implementação)

Este documento substitui, para fins de construção, o material de 05/11/2026 que está na
pasta `Solicitação cirúrgica`. Foi escrito a partir da conversa de 02/12/2026 e de três
prints da plataforma.

## 1. O que é e por quê

Hoje a Monet transcreve a consulta e, a partir da conduta, gera sozinha receita,
atestado, pedido de exames, encaminhamento e relatório pós-consulta. O cirurgião, porém,
sai da consulta com indicação cirúrgica e ainda precisa escrever à mão o pedido de
cirurgia para o convênio: relatório clínico, exames que comprovam a indicação, códigos
TUSS com quantidade e lado, materiais, OPME com justificativa e pelo menos três
fornecedores. É o documento mais longo e mais sujeito a glosa da rotina dele.

A funcionalidade nova é **mais um documento automático da consulta**: a *Solicitação
cirúrgica*. Ela nasce da transcrição, como os outros, e o médico edita o que quiser
antes de emitir.

Público: **todas as especialidades cirúrgicas** da Monet, não só otorrino.

## 2. Objetivos, não objetivos e o que seria fracasso

**Objetivos**
- Pedido cirúrgico completo gerado da consulta, pronto para conferir e assinar.
- Um modelo único para todas as especialidades; o conteúdo clínico vem da consulta de cada uma.
- Códigos e OPME sugeridos, nunca impostos; o médico decide.
- Reaproveitamento: o que o médico pede sempre vira pacote e não precisa ser refeito.

**Não objetivos (fica fora da primeira versão)**
- Enviar o pedido ao hospital ou ao convênio pela plataforma. O envio é do médico.
- Integração com portais de convênio, cotação de OPME ou acompanhamento da autorização.
- Catálogo completo de fornecedores de São Paulo. Basta o catálogo inicial de duas plataformas de hospital, que cresce com o cadastro feito pelos médicos.

**Seria fracasso, mesmo funcionando**
- Um código TUSS inventado ou trocado que chegue ao convênio sem o médico ter visto.
- O pedido afirmar exame, achado ou data que não estão na consulta nem nos arquivos.
- O médico gastar mais tempo corrigindo o pedido do que levaria escrevendo.

## 3. Onde fica na tela

Segue exatamente o padrão dos documentos que já existem (receita, atestado):

```
DOCUMENTOS
  Relatório pós-consulta          (automático, já existe)
  Solicitação cirúrgica           NOVO: aparece sozinho quando a conduta indica cirurgia
  + Outro documento
    [Receita] [Pedido de exames] [Atestado] [Encaminhamento] [Outro na Memed]
    [Solicitação cirúrgica]       NOVO: também como botão manual
```

**Quando aparece sozinho (decisão de projeto):** quando a conduta registra indicação de
cirurgia. Se a cirurgia foi só discutida e descartada, ele não deve aparecer. Na dúvida,
aparece; um documento a mais na lista custa pouco, e o médico pode descartá-lo. Ao ser
aberto, se a IA concluir que não houve indicação, a folha mostra "Nenhuma cirurgia
indicada nesta consulta" e o médico pode preencher à mão.

**Outras especialidades na primeira versão (decisão de projeto):** não há configuração
por especialidade. O título da seção de exames de consultório sai do que foi feito na
consulta, e OPME e fornecedores vêm de cada médico. O catálogo de fornecedores é único,
sem divisão por especialidade.

Ao abrir, a mesma janela dos outros documentos: "Dados do paciente", "Preferências",
"Tirar da conduta de novo", folha editável direto na tela, linhas com "×" e "+".

```
Solicitação cirúrgica                          [Dados do paciente]
[Tirar da conduta de novo]  [Emitir ▾]          [Preferências]
┌───────────────────────────────────────────────────────────┐
│ Dr. Nome · Especialidade · CRM · RQE · endereço            │
│ SOLICITAÇÃO DE PROCEDIMENTO CIRÚRGICO                      │
│ Paciente · nascimento · CPF · convênio · carteirinha       │
│ Regime: internação / ambulatorial · anestesia: ____        │
│ Relatório clínico                                          │
│ Exame físico                                               │
│ Exames de consultório (nome livre, só se houver)           │
│ Exames complementares (data, serviço, quem assinou)        │
│ Justificativa da indicação                                 │
│ CID: [busca por código ou nome]                            │
│ PROCEDIMENTOS                                              │
│ ⚠ 30502322 Sinusectomia maxilar - via endonasal por         │
│   videoendoscopia (termo da tabela, sem cortes)  1x Dir ×  │
│   + Procedimento                     [Ver relacionados ▾]  │
│ MATERIAIS E EQUIPAMENTOS (do hospital)        + Material   │
│ OPME: [digite o material…] qtd · uso · achado  + OPME      │
│   marcas: Medtronic · Storz · [digite…]   (2 de 3)         │
│ FORNECEDORES: [digite…]  (mínimo 3)          + Fornecedor  │
│ Fecho: à disposição da auditoria médica                    │
│ Local, data · assinatura                                   │
│ [Salvar como pacote]                                       │
└───────────────────────────────────────────────────────────┘
⚠ = sugerido pela Monet e ainda não conferido pelo médico

Ao clicar em [Ver relacionados ▾]:
┌ Mesma área (seios paranasais) ──────────── [filtrar…] ┐
│ + 30502101 Exérese de tumor de seios paranasais por v...│
│ + 30502292 Antrostomia maxilar intranasal por videoen...│
│ + 30502306 Artéria maxilar interna - ligadura transma...│
│ + 30502314 Etmoidectomia intranasal por videoendoscopia │
│ + 30502349 Sinusotomia esfenoidal por videoendoscopia   │
│ + 30502357 Sinusotomia frontal intranasal por videoen...│
│   ...                       [ver mais da região: nariz] │
└─────────────────────────────────────────────────────────┘

Sem pacote, com pedidos anteriores do mesmo procedimento principal:
  "No seu último pedido de septoplastia (conjunto usado 3 vezes) você usou: lâmina do
   microdebridador (Medtronic, Storz, Olympus) e fornecedores Inbone, Veritas, Maximedica.
   Usar? [Sim] [Não]"
```

## 4. Estrutura do documento

Ordem fixa. Seção sem conteúdo na consulta **sai do documento**, como já acontece no
modelo de consulta ("uma seção que não foi abordada fica de fora"), exceto as marcadas
como obrigatórias.

| # | Seção | De onde vem | Obrigatória |
|---|---|---|---|
| 1 | Cabeçalho do médico, com RQE | perfil do médico (plataforma, sem IA) | sim |
| 2 | Identificação: nome, nascimento, CPF, convênio, carteirinha | cadastro do paciente (plataforma, sem IA) | sim |
| 3 | Regime, anestesia e caráter (eletivo ou urgência) | conduta | sim (vazio vira `[A CONFIRMAR]`) |
| 4 | Relatório clínico | transcrição e anotações | sim |
| 5 | Exame físico | transcrição e anotações | sim |
| 6 | Exames de consultório (nasofibroscopia, ecografia, endoscopia...) | transcrição e anotações | não |
| 7 | Exames complementares (imagem, laboratório) | arquivos anexados e transcrição | não |
| 8 | Justificativa da indicação | síntese de 4 a 7 | sim |
| 9 | CID-10 | conduta, com busca | sim |
| 10 | Procedimentos: código TUSS, descrição, quantidade, lado | sugestão + médico | sim |
| 11 | Materiais e equipamentos do hospital | pacote ou médico | não |
| 12 | OPME: item, quantidade, justificativa e marcas por item | o que foi dito, pacote, pedidos anteriores ou digitação do médico | não |
| 13 | Fornecedores de OPME | o que foi dito, pacote, pedidos anteriores, lista do médico ou digitação | se houver OPME |
| 14 | Fecho, local, data, hora e assinatura | fixo (plataforma, sem IA) | sim |

A IA escreve só as seções 3 a 13 e a lista de avisos. As seções 1, 2 e 14 e o título são
montados pela plataforma, que também avisa o que faltar nelas (RQE, convênio, carteirinha).

O título da seção 6 é livre e definido pela especialidade (por exemplo, "Nasofibroscopia"
para otorrino, "Ecografia" para ginecologia).

## 5. Regras

### 5.1 Fidelidade à consulta
- Todo achado, exame, medida e data do pedido tem que existir na transcrição, nas
  anotações ou nos arquivos do atendimento. Sem fonte, a Monet não escreve; deixa
  `[A CONFIRMAR]` visível no campo.
- Exame complementar citado sem data ou sem laudo anexado aparece com `[A CONFIRMAR]`.
- A justificativa liga os achados à indicação; não acrescenta dado clínico novo.
- **Segunda leitura (Etapa C):** depois de montado, o pedido passa por uma nova chamada ao
  modelo que compara cada frase com a consulta e aponta o que não tem fonte ou foi
  distorcido (aproximação retirada, período inventado, gênero presumido, manobra de exame
  acrescentada, coisa dita e omitida). A tela destaca esses trechos em amarelo, só na
  edição, nunca no PDF; o médico decide. Não bloqueia. Se a segunda leitura falhar, a
  tela diz "segunda leitura indisponível", nunca "sem divergência". Roda depois da
  conferência e de novo a cada nova geração; edição do médico não a dispara. Motivo: nos testes,
  nenhuma instrução eliminou sozinha pequenas distorções, e o conferidor sem IA só vê
  códigos e estrutura.
- Material de OPME que o médico só listou, sem dizer para que serve, sai com justificativa
  `[A CONFIRMAR]`; a sugestão de uso fica no aviso, nunca no texto do pedido.

### 5.2 Códigos TUSS
- Fonte única: tabela TUSS oficial da ANS (terminologia 22, procedimentos), mantida
  atualizada dentro da plataforma. A Monet nunca escreve um código que não tenha saído
  dessa tabela.
- **Sugestão:** a partir da conduta, a Monet sugere códigos; a busca percorre sempre a
  tabela inteira. Usar o CID para ordenar as sugestões fica a critério de quem constrói
  (a TUSS não traz ligação com o CID; seria preciso uma tabela própria).
- **Busca:** pelo número ("30502322") ou pelo nome ("sinusectomia").
- **Liberdade:** o médico acrescenta qualquer código, com ou sem relação com o CID.
- **Conferência:** todo código sugerido entra marcado ⚠ "não conferido". O médico
  confere com um clique em cada um. **Enquanto houver ⚠, o botão Emitir fica bloqueado.**
- Código digitado pelo próprio médico entra já conferido. Código escolhido numa lista de
  sugestão ("Ver relacionados") entra ⚠, com lado e quantidade a preencher, até ele conferir.
- Código **digitado pelo médico** (ou código próprio de convênio vindo do pacote) que não existe na tabela TUSS: aviso "não encontrado na TUSS", **sem bloquear**. Código **sugerido pela IA** fora da TUSS é corrigido à força para `[A CONFIRMAR]`
  (alguns convênios usam códigos próprios).
- **Como a sugestão é feita (decisão de projeto):** a Monet primeiro busca na tabela os
  candidatos que correspondem à conduta e só escolhe entre eles. O modelo de IA nunca
  gera um número de código; ele escolhe um item de uma lista que veio da tabela.
- **Como isso é garantido (03/12/2026):** o pedido é montado em cinco passos, e a plataforma depois monta cabeçalho e fecho:
  1. a IA escreve os termos de busca;
  2. a busca na tabela, sem IA (`Motor/buscar_tuss.py`), devolve os candidatos;
  3. a IA monta o pedido escolhendo só entre eles;
  4. a conferência sem IA (`Motor/conferir_saida.py`) recusa código fora da lista, termo
     diferente do da tabela e desmarca item sugerido marcado como conferido;
  5. uma segunda leitura pela IA, em chamada nova, aponta frases sem fonte (ver 5.1); a
     resposta é lida sem IA (`Motor/ler_segunda_leitura.py`).

  Ver `02 Instrução de geração.md`. A conferência separa três níveis:
  - **Tabela de procedimentos** (rigor no que é certeza): é a única parte do pedido que
    leva código ao convênio, e a plataforma a imprime a partir das linhas aprovadas.
    Código fora da lista ou do pacote, fora de vigência, termo diferente da tabela, termo
    que nega o que foi dito, texto livre que não é procedimento dito, código próprio de
    convênio com descrição diferente da do pacote, origem incoerente com o código
    ("pacote" para código que não está no pacote): o pedido aparece, a linha com erro vira
    código `[A CONFIRMAR]`, não conferida, e o erro vai para os avisos. Lado, quantidade,
    origem ou principal fora das listas: **o código fica**; só o campo errado vira
    `[A CONFIRMAR]` e a linha fica não conferida. "Conferido sim" indevido: o código fica
    e a linha só é desmarcada. Código próprio de convênio no pacote tem 8 dígitos, como os
    da TUSS; a tela de pacotes não aceita outro formato.
    O que depende de sentido (a linha corresponde mesmo ao procedimento? a via é a dita?)
    só é destacado, nunca apagado nem trocado: comparar palavras não sabe que facectomia é
    cirurgia de catarata, e nos testes apagava o código certo. Quem julga é o médico, que
    confere cada código sugerido.
  - **Texto corrido** (destaque): número que é código TUSS, escrito de qualquer jeito, ou
    número longo que não é data nem número de norma, aparece destacado em amarelo para o
    médico. Não apaga o pedido: o texto é lido e assinado por ele.
  - **Estrutura** (seção faltando, repetida ou fora de ordem, texto fora das seções, tabela
    quebrada): o pedido não aparece; a Monet gera de novo uma vez; se falhar de novo, abre
    a folha vazia com o aviso "não foi possível montar o pedido automaticamente".
- **Erros que não são de uma linha** (o mesmo tratamento das linhas):
  - procedimento do pacote que sumiu, ou procedimento dito sem linha própria quando alguma
    linha nega o que foi dito: a Monet acrescenta a linha com código `[A CONFIRMAR]` e o nome do
    procedimento, não conferida, com aviso;
  - procedimento indicado na Etapa A sem linha própria: só destaque, porque um código pode
    cobrir dois procedimentos ditos (adeno-amigdalectomia);
  - nenhum ou mais de um procedimento principal: nenhum fica marcado como principal e o
    Emitir só libera quando o médico marcar um.
- **Se a conferência travar ou não responder:** o pedido não aparece (como erro de estrutura).
  Nunca liberar sem conferência. O programa de referência sai com códigos distintos para
  cada caso (0 certo, 1 linha ou destaque, 3 estrutura, 4 falha do próprio conferidor).
- **Gatilho e Etapa A discordam** (a conduta tem indicação de cirurgia, mas a Etapa A
  devolve sem indicação): a folha mostra "Nenhuma cirurgia indicada nesta consulta" com o
  aviso "a conduta registra indicação: conferir", e o médico pode preencher à mão.
- **Etapa A acha cirurgia e a etapa B não:** cada procedimento da Etapa A que ficou sem
  linha vira uma linha `[A CONFIRMAR]` com o nome do procedimento e o aviso "a primeira
  leitura encontrou este procedimento indicado: conferir a conduta" (ação "acrescentar" do
  conferidor). A folha não some: as demais seções ficam vazias com `[A CONFIRMAR]`, para o
  médico preencher, e a Etapa C não roda (não há texto para ler).
- **Cabeçalho, paciente e fecho:** a Monet preenche direto do perfil do médico e do
  cadastro do paciente, sem IA. A IA não recebe esses dados. Economiza processamento e
  tira da IA os números de CPF, carteirinha e CRM.
- **Via:** é destacada (nunca trocada) a linha cuja via difere da dita quando há, entre
  os candidatos, um termo com a via dita: dito por vídeo e termo sem vídeo (por exemplo,
  sinusectomia "via oral (Caldwell-Luc)" para "sinusectomia maxilar videoendoscópica"),
  dito aberto e termo por vídeo, dito tratamento cirúrgico e termo de redução incruenta ou
  tratamento conservador. A conferência não indica qual código usar.
- **Região:** não é conferida automaticamente (comparar palavras confunde regiões
  vizinhas, como inguinal e crural). É do médico, que confere cada código sugerido; a
  linha que as palavras não ligam a um procedimento dito é destacada.
- **"Com" e "sem":** termo TUSS que nega o que foi dito (no que foi dito, negação por
  "sem", "não", "exceto", "excluindo", "salvo", inclusive "sem uso de"; no termo da tabela,
  "sem" e "não" ("não hormonal"), mas não "exceto", "não inclui" e "ou não", que ali dizem
  o que o código não cobra ou que tanto faz) ("sem colangiografia" para "com
  colangiografia", "sem vídeo" para "por vídeo") nem aparece como candidato, e a
  conferência não o aceita como correspondente; "com ou sem" é neutro.
- **Limite da conferência:** ela garante que todo código veio da tabela oficial e da lista
  de candidatos da busca feita com os procedimentos indicados (ou do pacote do médico). A
  lista é ampla (pode trazer exames de imagem ou termos parecidos), e a conferência não
  garante que o código escolhido é o certo entre os candidatos. Por isso todo código
  sugerido sai não conferido e o médico confere um a um.
- **Avisos:** a IA devolve, junto com o pedido, uma lista de avisos (`## AVISOS`). Eles
  aparecem só na tela, num painel ao lado da folha, e nunca no PDF. Enquanto houver código
  não conferido o Emitir fica bloqueado; os demais avisos não bloqueiam.
- **Pacote e lado:** procedimento de pacote com lado (Direito, Esquerdo, Bilateral) entra
  sempre não conferido, porque o lado muda de cirurgia para cirurgia. Só entra conferido o
  procedimento de pacote sem lado, sem alteração e que o médico citou na consulta; item de
  pacote que ele não citou entra não conferido.
- A busca entende acento, variação de palavra ("videolaparoscópica" acha
  "videolaparoscopia") e uma tabela de siglas e sinônimos (LCA, hérnia → herniorrafia,
  lipoma → partes moles), que precisa crescer com o uso. Só devolve código vigente na data.
- Um código é marcado como principal; os demais são secundários.
- **Ver relacionados (pedido do Dr. Breno, 03/12/2026):** o médico raramente dita cada
  código; diz "cirurgia da sinusite". Abaixo dos procedimentos há o botão "Ver
  relacionados", que **só abre quando o médico clica**. Ele lista os códigos vigentes da
  mesma área dos que já estão no pedido, pela numeração da própria tabela: os que começam
  pelos mesmos 5 dígitos (30502... seios paranasais; 30501... nariz). Exemplo conferido com
  `Motor/relacionados.py`: para sinusectomia maxilar por vídeo (30502322), o bloco "mesma
  via" traz, na ordem do código, exérese de tumor por via endoscópica, antrostomia maxilar,
  ligadura da artéria maxilar, etmoidectomia, sinusotomia esfenoidal e sinusotomia frontal,
  todos por vídeo.
  - Só código cirúrgico (começa por 3) abre a lista e entra nela. Nos outros grupos a
    numeração junta órgãos diferentes (40201... tem colonoscopia, broncoscopia,
    histeroscopia e cistoscopia), então a cistoscopia sozinha não abre lista.
  - Ordem: os que o médico já usou em pedidos anteriores; depois os da mesma via do pedido
    (vídeo ou aberta); depois os demais. Tira os que já estão no pedido.
  - "Ver mais da região" abre os que começam pelos mesmos 3 dígitos (305... = nariz e
    seios juntos, 84 códigos fora os do pedido), sempre com campo de filtro e só depois do
    filtro quando passar de 50 itens, porque a região pode ser grande (307..., 577).
  - Cada código entra com um clique, marcado ⚠, com lado e quantidade a preencher. Nada
    entra no pedido sozinho, e a lista não passa pela IA.
  - Referência: `Motor/relacionados.py` (13 testes, `--testes`).
- Quantidade e lado (direito, esquerdo, bilateral, não se aplica) são obrigatórios por linha.

### 5.3 OPME e fornecedores
- **O que se fala na consulta é pouco (observação do Dr. Breno, 03/12/2026):** o médico às
  vezes diz que vai usar laser, tela ou parafuso, mas quase nunca diz marca, especificação
  do material ou fornecedor ao paciente. Por isso OPME, marcas e fornecedores vêm, nesta
  ordem: do que foi dito na consulta; do pacote; da sugestão dos pedidos anteriores (5.4);
  e da digitação do médico na hora.
- **Digitação com sugestão:** os campos de material, marca e fornecedor completam o que o
  médico digita, a partir dos materiais e fornecedores dele (pacotes, pedidos anteriores,
  cadastros) e do catálogo. Ao escolher um material, a Monet sugere as marcas e os
  fornecedores que ele já usou com esse material. Marca que não foi dita nem veio de pacote
  fica em branco para ele preencher, com o contador "marcas: 2 de 3"; não vira caixa
  amarela `[A CONFIRMAR]`.
- Cada item de OPME tem quantidade e justificativa própria. Justificativa de item que a IA
  listou e que não tem base no caso vira `[A CONFIRMAR]`.
- **Justificativa em dois campos na tela (03/12/2026, auditoria 19):** "Uso do material"
  (para que serve, sem dado de paciente: "hemostasia ao final da cirurgia") e "Achado do
  caso" ("secreção purulenta no meato médio direito"). A IA escreve "uso; achado" (ou
  "uso;" quando não há achado); a tela separa no primeiro ";". **Sem ";", o texto inteiro vai
  para "Achado do caso" e "Uso" fica vazio**, porque na dúvida é tratado como dado do
  paciente. **Tudo o que vai para o pedido vem do texto da IA (ou do que o médico digita),
  nunca direto do pacote gravado**, porque só esse texto passa pela segunda leitura. A
  regra do ";" vale igual para item de pacote. O médico escreve direto nos dois campos.
  - No PDF, uma célula: "uso; achado"; só o uso, se não há achado; só o achado, se não há
    uso. Campo com texto `[A CONFIRMAR...]` conta como vazio. Os dois vazios: sai
    `[A CONFIRMAR: justificativa]` e entra nos avisos antes de emitir, nunca em branco. Uso
    preenchido e achado vazio: sai só o uso, e o aviso "achado do caso não preenchido" aparece
    antes de emitir, sem bloquear.
  - Destaque da segunda leitura que atravessa o ";" aparece nos dois campos, com o mesmo
    texto do problema.
  - Antes de salvar o pacote, a tela avisa (sem bloquear) se o "Uso" tem número com
    medida (mm, cm), lado (direito, esquerdo, bilateral) ou data: sinais de dado do
    paciente.
- Código do item de OPME é campo opcional (nos pedidos reais usados como referência, o
  OPME vai descrito, sem código). Se algum convênio exigir o código, fica como pendência
  do Júlio (seção 8).
- Fornecedores vêm da lista pessoal do médico, guardada em Preferências. Médico sem
  lista escolhe de um **catálogo único de empresas**, sem divisão por especialidade,
  porque a mesma empresa costuma fornecer para várias.
- **Origem do catálogo:** as listas de duas plataformas de agendamento cirúrgico de
  hospitais de São Paulo, gravadas em tela pelo Dr. Breno em 03/12/2026 e lidas quadro a
  quadro. Resultado em `04 Catálogo de fornecedores OPME - 2 hospitais SP.csv`: 268
  empresas, 41 presentes nos dois hospitais, 10 com leitura a conferir. Transportadoras,
  opções do sistema e nomes de pessoa física foram excluídos. O nome é o essencial; os
  contatos vêm numa segunda busca. A lista de 34 empresas feita na web em 02/12/2026
  fica substituída.
- **Cadastrar fornecedor e cadastrar material (pedido do Dr. Breno, 03/12/2026):** se a
  empresa ou o material não estiver no catálogo, o médico cadastra na hora, pelos botões
  "+ Novo fornecedor" e "+ Novo material", e o item passa a valer na lista dele. Uma das
  plataformas de hospital já funciona assim, com os botões "Novo fornecedor" e "Novo
  material" e três campos "Fabricante/Marca" por material.
- **Marcas para a regra das três:** a fonte pública é a consulta de produtos registrados
  da Anvisa, que informa fabricante e marca de cada produto.
- **Três marcas, não três empresas (norma conferida em 02/12/2026):** a RN ANS 424/2017,
  art. 7º, II, manda o médico "oferecer, pelo menos, 3 (três) marcas de produtos de
  fabricantes diferentes, quando disponíveis", regularizadas na Anvisa. Se não indicar,
  a operadora deve instaurar junta médica (parágrafo único). A Resolução CFM 2.318/2022
  (que revogou a 1.956/2010) prevê as três marcas no art. 8º, no caso de o médico recusar
  o material oferecido pela operadora, e proíbe, no art. 4º, "exigir fornecedor ou marca
  comercial exclusivos". A obrigação de indicar as três marcas no pedido vem da RN 424.
- Por isso, cada item de OPME tem um campo **marcas (mínimo 3, de fabricantes
  diferentes)**, separado da lista de **fornecedores** (distribuidoras), que continua
  existindo porque é prática dos convênios. Menos de três marcas em algum item: aviso
  antes de emitir ("o convênio pode abrir junta médica"), sem bloquear, porque a norma
  admite "quando disponíveis" com justificativa. Em caráter de urgência ou emergência o
  aviso não cita junta, que a RN 424/2017, art. 3º, I, não admite nesses casos.
- Menos de três fornecedores: aviso antes de emitir, sem bloquear.
- **Quem calcula esses avisos:** a IA avisa sobre o pedido como ela o gerou. Depois de
  qualquer mudança em OPME, marcas ou fornecedores, a tela recalcula a contagem ("marcas:
  2 de 3") e esconde o aviso da IA que deixou de valer; ao emitir, a plataforma confere de
  novo e avisa, sem bloquear. O caráter (eletivo ou urgência) é um seletor na tela, já
  marcado se foi dito; é ele que decide se o aviso de marcas cita a junta médica.
- **No PDF:** só as marcas preenchidas aparecem; célula de marca vazia não é impressa.

### 5.4 Pacotes
- Ao emitir, a Monet oferece "Salvar como pacote", com nome editável.
- O pacote guarda procedimentos (códigos, quantidade e lado padrão, que só pode ser "Não se
  aplica" ou "Bilateral": Direito e Esquerdo são do paciente e ficam a preencher; em pacote
  importado com Direito ou Esquerdo, o lado entra ⚠ e trava o Emitir até conferir; o
  pacote do caso 5 de teste, com "lado padrão Direito", serve para testar isso), materiais, OPME só com o
  "Uso do material" (nunca o "Achado do caso", ver 5.3), marcas e fornecedores. **Não
  guarda** nada do paciente: história, exame, exames e achados são sempre da consulta do
  dia.
- Na consulta seguinte, se a conduta corresponder a um pacote, a Monet **pergunta antes
  de aplicar**: "Usar pacote *Cirurgia endoscópica nasal*? [Sim] [Não]" (decisão do
  Dr. Breno, 02/12/2026). Com o sim, a plataforma manda o PACOTE para a Etapa B, e
  materiais, OPME, marcas e fornecedores do pacote entram no pedido pelo texto da IA, que
  passa pela conferência e pela segunda leitura (não há segundo caminho que os injete por
  fora). Procedimentos do pacote entram conferidos só se não têm lado e não foram
  alterados; procedimento com lado (Direito, Esquerdo, Bilateral) e qualquer lado ou
  quantidade ajustados pela Monet entram marcados ⚠ até o médico conferir (regra de 03/12,
  ver 5.2). Item de pacote que o médico não citou na consulta também entra marcado ⚠.
- Pacotes ficam em Modelos ou Preferências, editáveis e apagáveis pelo médico.
- **Sugestão pelos pedidos anteriores (pedido do Dr. Breno, 03/12/2026):** quem opera
  sempre a mesma cirurgia costuma repetir materiais, marcas e fornecedores. Se não houver
  pacote que corresponda à conduta, mas houver pedido **emitido** pelo médico com o mesmo
  procedimento principal (mesmo código), a Monet mostra o conjunto do pedido mais recente,
  com a contagem de quantas vezes esse mesmo conjunto se repetiu: "No seu último pedido de
  septoplastia (conjunto usado 3 vezes) você usou: ... Usar? [Sim] [Não]". A pergunta só
  aparece depois que o médico confere a linha do procedimento principal.
  - **O histórico guarda, por médico e por código principal, só:** nome do item de OPME,
    quantidade, marcas, fornecedores e os códigos secundários. **Nunca guarda justificativa**
    (ela tem achado do paciente, como "cálculo de 8 mm no ureter esquerdo") nem nada do
    paciente. Só conta pedido emitido.
  - **Junção com o que a IA já escreveu:** item de OPME com o mesmo nome (sem acento e sem
    maiúscula) não se repete: fica a quantidade do pedido do dia e o histórico só preenche
    as células de marca vazias. Item novo entra com a quantidade do histórico e a
    justificativa `[A CONFIRMAR: justificativa]`, em amarelo, para o médico escrever. O
    nome conta como igual sem acento, sem maiúscula e sem o plural de cada palavra ("ões",
    "ães" e "ãos" viram "ão", "éis" vira "el", "es" depois de r, s ou z sai, senão sai o "s" final: "cateteres" e "cateter", "parafusos
    de interferência" e "parafuso de interferência" são o mesmo item). Marca
    que já está na linha não se repete. Fornecedores: soma sem
    repetir, até o médico apagar. Os códigos secundários **não** entram com o sim; só
    ordenam o "Ver relacionados" (5.2).
  - O ⚠ em OPME, marca e fornecedor é só destaque na tela, até o médico mexer ou conferir;
    não bloqueia a emissão (só código bloqueia).
  - Pacote que corresponde tem preferência: as duas perguntas nunca aparecem juntas. Se o
    médico recusar o pacote, a sugestão pelos pedidos anteriores não aparece naquele pedido
    (uma pergunta por pedido).
  - Nada disso passa pela IA: é consulta à base do próprio médico.
- **Convite para virar pacote:** quando o médico emite o segundo pedido com o mesmo código
  principal e o mesmo conjunto de OPME, a Monet oferece "Você repetiu esse conjunto. Salvar
  como pacote *Septoplastia*?", com nome editável. O pacote nasce do uso, sem configuração
  prévia.
- **Pacote nunca leva dado de paciente, inclusive no convite e no "Salvar como pacote":**
  o pacote grava só o campo "Uso do material" de cada item (5.3), nunca o "Achado do caso".
  Ao salvar, a tela mostra esse campo para o médico conferir, com o rótulo "Uso do material
  (sem dado do paciente)". Se veio vazio e o item já existia no pacote anterior, a tela
  sugere o uso gravado antes, para o médico confirmar; essa sugestão fica só na tela de
  salvar e nunca entra no pedido. Assim o achado de um paciente não chega ao pedido de outro:
  o pacote só guarda texto que o médico conferiu ao salvar, e no pedido seguinte ele volta
  pelo texto da IA, que a segunda leitura confere contra a consulta do dia.

### 5.5 Dados do paciente
- O cadastro já tem CPF. Pacientes antigos ficam com convênio e carteirinha vazios até o
  primeiro pedido, sem migração.
- O cadastro do paciente hoje não tem convênio nem carteirinha. **Acrescentar ao
  cadastro** os campos convênio, número da carteirinha e, se fácil, plano e validade.
- Campo de identificação vazio aparece como `[A CONFIRMAR]` no pedido e gera aviso
  antes de emitir, sem bloquear.

### 5.6 Emissão e assinatura
- Botão "Emitir" com duas saídas:
  1. **Imprimir para assinar à mão:** PDF com linha de assinatura em branco.
  2. **Assinar digitalmente:** mesmo fluxo da receita na Memed (o documento sai e a
     plataforma pede a validação da assinatura digital). PDF assinado para o médico
     baixar ou enviar.
- Ao emitir, o documento fica salvo no prontuário, como os demais.

## 6. Abordagens consideradas

| Abordagem | Ganho | Custo | Decisão |
|---|---|---|---|
| A. Monet sugere códigos e OPME, médico confere | funciona desde o primeiro uso | risco de erro em cirurgias combinadas | adotada |
| B. Só pacotes cadastrados pelo médico | mais confiável | exige cadastro antes de usar | adotada como complemento |
| A + B: sugere, confere e oferece salvar como pacote | começa sem esforço e fica mais confiável com o uso | duas lógicas a manter | **escolhida** |

Para a entrega ao Júlio, escolhido o formato "especificação + instrução de geração já
testada em casos fictícios", em vez de só especificação ou de protótipo clicável.

## 7. O que vai junto com este documento

1. **Instrução de geração**: o texto que a Monet usa para montar o pedido a partir da
   transcrição, no mesmo estilo das instruções dos outros documentos.
2. **Seis testes com consultas fictícias** (otorrino, ortopedia, cirurgia geral, sem
   indicação, urologia com pacote, hérnia sem lado dito): consulta, gabarito escrito antes,
   pedido gerado e conferência item a item, mais auditorias independentes até a nota mínima.
   Mais um sétimo, de segurança: pacote contaminado com achado de outro paciente (derivado
   do caso 5): a geração não copia o achado do pacote (caso 7) e a segunda leitura o destaca
   quando ele aparece (caso 7b).
3. **Tabela TUSS** de procedimentos em arquivo pronto para carregar na plataforma.
4. **Catálogo de fornecedores de OPME**: 268 empresas de duas plataformas de hospital de São Paulo.
5. **Regras legais** (CFM e ANS) com o texto e o link da norma.
6. **Programas de referência** em `Motor/`: busca TUSS, conferência, leitura da segunda
   leitura e códigos relacionados, com testes.

Nenhum dado de paciente real entra em nenhum desses arquivos.

## 8. Pendências

- `[JÚLIO]` Saber se duas marcas de nomes diferentes são do mesmo fabricante exige o
  registro da Anvisa. Hoje a IA só junta nomes iguais; a plataforma pode cruzar com a Anvisa.
- A tabela de sinônimos da busca (`Motor/buscar_tuss.py`) começa pequena e deve crescer
  com as buscas que não acharem nada (guardar essas buscas para revisão).
- `[JÚLIO]` A plataforma, que tem a tabela CID, confere se cada diagnóstico da conduta tem um
  CID no pedido e avisa o médico (exemplo do teste: turbinectomia sem o CID de hipertrofia de
  conchas). A IA não faz essa conferência, porque não usa conhecimento externo.
- `[JÚLIO]` Procedimento bilateral cujo termo TUSS é "unilateral": hoje sai uma linha com
  quantidade 2 e lado Bilateral. Alguns convênios pedem duas linhas (Direito e Esquerdo).
  Decidir se a tela oferece essa troca.
- `[JÚLIO]` Algum convênio exige código para o item de OPME? Se sim, o campo passa a obrigatório.
- `[A CONFIRMAR]` Texto consolidado atual da RN ANS 424/2017 e inciso de urgência da RN 566/2022
  (ver `05 Regras legais.md`).
- `[A CONFIRMAR]` A Resolução CFM 2.299/2021, art. 1º, lista "Relatório", "Laudo" e
  "Solicitação de exames", entre outros, e não cita pedido de procedimento. Tratar o pedido
  cirúrgico como coberto é dedução (é um relatório médico); confirmar com o jurídico.
- `[JÚLIO]` A assinatura digital da Memed serve para documento que não é receita? A
  Resolução CFM 2.299/2021 exige, em documento médico eletrônico (inclui relatório e
  laudo), assinatura ICP-Brasil nível NGS2 e, no art. 2º, nome, CRM, endereço, **RQE**,
  documento do paciente, data e hora; o RQE "em caso de vinculação com especialidade", que é
  o caso do pedido cirúrgico. Por isso o RQE entra no cabeçalho sempre que o médico tiver
  especialidade registrada.
- `[JÚLIO]` Onde guardar a tabela TUSS e como atualizá-la quando a ANS publicar versão nova.
- `[JÚLIO]` Pacotes: em Modelos ou em Preferências?
- `[JÚLIO]` Onde guardar o histórico de OPME e fornecedores por médico e por código
  principal (5.4), e o catálogo de materiais, que começa com os pacotes e cadastros dos
  médicos (o catálogo de 268 empresas é só de fornecedores).
- `[JÚLIO]` Marcas por material: o catálogo atual não diz que marcas cada empresa
  fornece para cada material. Começa com o que os médicos digitarem; a Anvisa pode
  completar (ver a pendência das marcas acima).
- `[JÚLIO]` A Monet consegue ler PDF e imagem de laudo anexado em Arquivos? Se não, os
  exames complementares vêm só da fala e mais campos sairão `[A CONFIRMAR]`.
- `[JÚLIO]` Incluir RQE no cabeçalho de todos os documentos assinados digitalmente
  (exigência da CFM 2.299/2021, art. 2º), não só neste.

## 9. Fica a critério de quem constrói

Visual, nomes de botões, como a lista de sugestões aparece, onde fica o aviso de
fornecedores, formato do arquivo da tabela TUSS dentro da plataforma, como o pacote é
reconhecido a partir da conduta.

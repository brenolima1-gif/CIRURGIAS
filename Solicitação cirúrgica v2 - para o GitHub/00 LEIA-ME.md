# Solicitação cirúrgica automática: pacote para o Júlio

Versão 2, 03/12/2026. Autor do pedido: Dr. Breno Lima de Almeida. Tudo aqui é fictício:
nenhum caso usa paciente real.

## O que é

Um documento novo no prontuário da Monet, ao lado de receita e atestado: a **Solicitação de
procedimento cirúrgico**. Ele nasce sozinho da consulta transcrita, abre numa folha editável
e só sai depois que o médico confere e assina. Vale para todas as especialidades
cirúrgicas. Traz identificação, relatório clínico, exame físico, exames, justificativa, CID,
códigos TUSS com quantidade e lado, materiais, OPME com quantidade, justificativa e três
marcas, e no mínimo três fornecedores. O médico pode salvar um conjunto como "pacote" e
reaproveitar; a Monet pergunta "Usar pacote X?" antes de aplicar.

Duas coisas o médico quase nunca fala na consulta, e o desenho conta com isso:
- **Os códigos de cada procedimento.** Ele diz "cirurgia da sinusite". O botão "Ver
  relacionados" mostra, quando ele pede, os códigos da mesma área pela numeração da
  tabela (seios paranasais, nariz), primeiro os que ele já usou e os da mesma via.
- **Marca, especificação do material e fornecedor.** Vêm do pacote, da sugestão pelos
  pedidos anteriores do médico com o mesmo procedimento principal ("Nos seus últimos 3
  pedidos de septoplastia você usou... Usar?") ou da digitação com sugestão. Depois do
  segundo pedido igual, a Monet oferece salvar como pacote. "Ver relacionados", a sugestão
  pelos pedidos anteriores e o convite não passam pela IA e só entram com o clique do
  médico. Pacote e histórico são feitos para **não guardar achado de paciente**: a
  justificativa do OPME tem dois campos na tela, "uso do material" e "achado do caso"; o
  pacote grava só o uso, que o médico confere ao salvar (a tela avisa se ali houver medida,
  lado ou data), e o histórico não grava justificativa nenhuma. No pedido seguinte, nada
  entra direto do pacote: volta pelo texto da IA, que a segunda leitura confere.

## Por onde começar

1. `01 Desenho da funcionalidade.md`: o que construir, a tela, as regras, as decisões já
   tomadas com o Breno e as pendências marcadas `[JÚLIO]` (seção 8).
2. `02 Instrução de geração.md`: o texto que vai para o modelo de IA, em três chamadas
   (Etapa A, B e C), e o fluxo completo com os passos sem IA.
3. `Motor/`: quatro programas de referência em Python, com testes, sem dependências, que mostram o
   comportamento esperado dos passos sem IA. Não são código de produção.
4. `Exemplos/`: seis consultas fictícias com o gabarito escrito antes da geração e a saída
   da última rodada de teste, mais o caso 7, de segurança: pacote contaminado com achado de
   outro paciente, que a geração não pode copiar e a segunda leitura tem de destacar.
5. `Simulação/`: uma página que roda no navegador e mostra o caminho inteiro na tela da
   Monet, do caso 1 de otorrino até o PDF final. É ilustração, não código de produção.

## Como o pedido é montado

A IA nunca escolhe código de cabeça. A Etapa A lê a consulta e devolve só os nomes dos
procedimentos indicados. A busca (sem IA) procura esses nomes na tabela TUSS vigente e
devolve a lista de candidatos; a plataforma soma os códigos do pacote. A Etapa B escreve o
miolo do pedido escolhendo só entre esses candidatos. A conferência (sem IA) corrige à força
o que é certeza e destaca o resto. A Etapa C relê cada frase contra a consulta e destaca o
que não tem fonte. Por fim a plataforma monta cabeçalho, dados do paciente e fecho direto do
cadastro, sem IA.

Duas garantias sustentam o desenho. Primeira: nenhum código chega ao convênio como
"conferido" sem o médico ter visto; só passa marcado item de pacote sem lado, sem alteração
e citado na consulta, e todo código sugerido sai "não conferido". Segunda: a conferência
sem IA só apaga um código quando tem certeza (código fora da lista ou do pacote, fora de
vigência, termo diferente da tabela, negação explícita como "sem colangiografia" para "com
colangiografia"). O que depende de sentido, como saber se a linha é mesmo o procedimento
dito, só é destacado: comparar palavras não sabe que facectomia é cirurgia de catarata, e
nos testes isso apagava o código certo.

## Arquivos

| Arquivo | O que é |
|---|---|
| `README.md` | Este texto (o GitHub o mostra na página inicial) |
| `ESTADO.md` | Onde parou, decisões, próximo passo e pendências |
| `CLAUDE.md` | Instruções para o Claude Code, se for usado na implementação |
| `01 Desenho da funcionalidade.md` | Especificação |
| `02 Instrução de geração.md` | Instrução ao modelo (versão 4.13) |
| `03 Tabela TUSS 22 procedimentos (ANS 202611).csv` | Tabela oficial usada nos testes (5.998 termos) |
| `04 Catálogo de fornecedores OPME - 2 hospitais SP.csv` | Catálogo único inicial: 268 empresas de dois hospitais |
| `05 Regras legais.md` | Normas citadas, com o trecho conferido na fonte |
| `Motor/buscar_tuss.py` | Busca na tabela, com sinônimos e leitura de "com/sem" |
| `Motor/conferir_saida.py` | Conferência do pedido; responde em JSON com a ação para a plataforma |
| `Motor/ler_segunda_leitura.py` | Lê a resposta da Etapa C sem IA |
| `Motor/relacionados.py` | Lista do botão "Ver relacionados", sem IA (13 testes) |
| `Motor/testar_conferidor.py` | 106 testes, um deles sobre a tabela inteira |
| `Exemplos/conferencia.md` | Registro das auditorias e das rodadas de teste |
| `Exemplos/Para ler/` | Os seis casos em PDF e Word: consulta, pedido que sai e avisos da tela |
| `Exemplos/Histórico das rodadas/` | Saídas das rodadas anteriores, para consulta |
| `Arquivo/` | Lista antiga de fornecedores, substituída pelo catálogo |

Para rodar os testes: `python3 -I Motor/testar_conferidor.py` e
`python3 -I Motor/ler_segunda_leitura.py --testes` e `python3 -I Motor/relacionados.py --testes`.

## Como foi validado

Treze rodadas de teste nos seis casos, mais o caso 7 de segurança, e vinte e duas auditorias
adversariais independentes. A 17ª deu nota 9,5 no núcleo (códigos), depois de testar pedidos
corretos de mais de vinte procedimentos de dez especialidades sem nenhuma troca indevida de
código. As mudanças da versão 2.1 (OPME, histórico, "Ver relacionados", pacote sem dado de
paciente) passaram por mais cinco auditorias; a 22ª deu 9,5, sem grave nem moderado.
Registro completo em `Exemplos/conferencia.md`.

## O que ainda depende de você (Júlio)

Está na seção 8 do desenho. Em resumo: se a assinatura da Memed serve para documento que
não é receita; onde guardar a tabela TUSS e como atualizá-la; se os pacotes ficam em
Modelos ou em Preferências; se a Monet lê PDF e imagem de laudo anexado; RQE no cabeçalho
de todo documento assinado; procedimento bilateral com termo "unilateral"; código de OPME
exigido por algum convênio; checagem de fabricante pelo registro da Anvisa; e a tabela de
sinônimos da busca, que começa pequena e deve crescer com o uso; onde guardar o histórico
de OPME por médico e o catálogo de materiais e marcas.

Dr. Breno Lima de Almeida
CRM 230594 · RQE 139934

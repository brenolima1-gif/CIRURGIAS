# CLAUDE.md: solicitação cirúrgica automática na Monet

Este repositório é a especificação de um documento novo da plataforma Monet Health: a
**Solicitação de procedimento cirúrgico**, gerada da consulta transcrita, conferida e assinada
pelo médico. Não é código de produção. Aqui ficam o desenho, a instrução ao modelo, casos de
teste fictícios e programas de referência em Python que mostram o comportamento esperado dos
passos sem IA.

## Por onde começar

1. Leia `README.md` e `ESTADO.md`.
2. Leia `01 Desenho da funcionalidade.md` (o que construir) e `02 Instrução de geração.md`
   (o texto das etapas A, B e C ao modelo, e o fluxo completo).
3. Rode os testes antes de mudar qualquer coisa, e de novo depois:
   - `python3 -I Motor/testar_conferidor.py` (106 testes)
   - `python3 -I Motor/ler_segunda_leitura.py --testes` (19 testes)
   - `python3 -I Motor/relacionados.py --testes` (13 testes)

   Os programas usam só a biblioteca padrão do Python.

## Regras que não mudam sem o Dr. Breno

- **Nenhum código TUSS chega ao convênio sem o médico ter visto.** Todo código sugerido sai
  "não conferido", e o Emitir trava até ele conferir. Só sai marcado como conferido o item de
  pacote sem lado, sem alteração e citado na consulta.
- **A IA nunca escolhe código de cabeça.** Ela escolhe só entre os candidatos que a busca na
  tabela vigente devolve (`Motor/buscar_tuss.py`).
- **A conferência sem IA só corrige à força o que é certeza** (`Motor/conferir_saida.py`). O que
  depende de sentido é só destacado.
- **Nada de um paciente vai para o pedido de outro.** O pacote e o histórico não guardam
  achado. Nada entra no pedido direto do pacote: tudo passa pelo texto da IA, conferido pela
  segunda leitura (Etapa C), ou pela digitação do médico.
- **Sem dado de paciente real neste repositório.** Todos os casos são fictícios. Não
  acrescente caso real, nem com nome apagado.
- **Campo sem fonte fica `[A CONFIRMAR]`**, nunca preenchido por suposição.

## Convenções

- Tudo em português, em Markdown.
- Casos de teste em `Exemplos/`:
  - `caso-N-*.md` é a consulta, e `*-gabarito.md` foi escrito antes da geração;
  - `caso-N-saida.md` e `caso-N-etapaC.txt` são as saídas da última rodada;
  - `Exemplos/conferencia.md` registra cada auditoria e cada rodada.
- Mudança na instrução ou no desenho entra no histórico no fim de `02 Instrução de geração.md`,
  com versão e data.
- Pendências marcadas `[JÚLIO]` estão na seção 8 do desenho.

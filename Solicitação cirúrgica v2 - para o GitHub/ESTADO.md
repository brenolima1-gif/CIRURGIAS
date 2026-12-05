# ESTADO: Solicitação cirúrgica automática na Monet

Atualizado em 05/12/2026. Dono do pedido: Dr. Breno Lima de Almeida. Quem implementa: Júlio.

## Onde parou

Especificação e instrução prontas para implementar, com os casos de teste e os programas de
referência. Não há nada construído dentro da Monet ainda.

- Desenho da funcionalidade: versão 2.1 (`01 Desenho da funcionalidade.md`).
- Instrução de geração ao modelo: versão 4.13 (`02 Instrução de geração.md`).
- Testes sem IA: 106 do conferidor, 19 da segunda leitura e 13 dos códigos relacionados, todos
  passando.
- Treze rodadas de teste com os seis casos fictícios, mais o caso 7 de segurança (pacote
  contaminado com achado de outro paciente).
- Vinte e duas auditorias adversariais independentes. A 22ª deu 9,5, sem problema grave nem
  moderado. O registro completo está em `Exemplos/conferencia.md`.

## Decisões já tomadas com o Dr. Breno (não reabrir sem falar com ele)

- Um modelo único para todas as especialidades cirúrgicas.
- A IA nunca escolhe código de cabeça: escolhe só entre os candidatos que a busca na tabela
  TUSS devolve.
- Todo código sugerido sai "não conferido", e o botão Emitir trava até o médico conferir.
- Pacotes salvos pelo médico, com a pergunta "Usar pacote X?" antes de aplicar.
- Marca, especificação do material e fornecedor quase nunca são ditos na consulta. Vêm do
  pacote, dos pedidos anteriores do médico ou da digitação com sugestão.
- O botão "Ver relacionados" só abre quando o médico clica, e vale só para código cirúrgico.
- A justificativa do OPME tem dois campos, "uso do material" e "achado do caso". O pacote grava
  só o uso, e nada entra no pedido direto do pacote.
- O catálogo de fornecedores é único, com 268 empresas de dois hospitais de São Paulo.
- A assinatura pode ser à mão ou digital. O envio ao convênio ou ao hospital é do médico.

## Próximo passo

1. O Júlio lê o `README.md`, depois o `01 Desenho da funcionalidade.md`.
2. Responde as pendências marcadas `[JÚLIO]` (seção 8 do desenho, resumidas abaixo).
3. Implementa na Monet, usando os programas de `Motor/` como referência de comportamento e os
   casos de `Exemplos/` como teste de aceitação.

## Pendências

**Do Júlio:**
- A assinatura digital da Memed serve para documento que não é receita?
- Onde guardar a tabela TUSS e como atualizá-la quando a ANS publicar versão nova.
- Pacotes ficam em Modelos ou em Preferências?
- Onde guardar o histórico de OPME por médico e o catálogo de materiais e marcas.
- A Monet consegue ler PDF e imagem de laudo anexado?
- Incluir o RQE no cabeçalho de todos os documentos assinados.
- Procedimento bilateral quando o termo da tabela é "unilateral": uma linha ou duas?
- Algum convênio exige código para o item de OPME?
- Marcas do mesmo fabricante: conferir pelo registro da Anvisa.
- A tabela de sinônimos da busca precisa crescer com o uso.

**`[A CONFIRMAR]`, com o jurídico:**
- Texto consolidado atual da RN ANS 424/2017 e o inciso de urgência da RN 566/2022.
- Se a Resolução CFM 2.299/2021, art. 1º, cobre o pedido cirúrgico (hoje é dedução).

**Do Dr. Breno:**
- Conferir os 10 nomes marcados no catálogo de fornecedores.

**Lacunas leves de teste:**
- A segunda leitura não foi rodada sobre a saída real do caso 7.
- Quando o mesmo trecho aparece em duas linhas do OPME, o destaque não diz em qual linha está.

## Onde está cada coisa

| O quê | Onde |
|---|---|
| Visão geral e por onde começar | `README.md` |
| O que construir, a tela, as regras e as pendências | `01 Desenho da funcionalidade.md` |
| Texto enviado ao modelo nas etapas A, B e C | `02 Instrução de geração.md` |
| Tabela TUSS usada nos testes | `03 Tabela TUSS 22 procedimentos (ANS 202611).csv` |
| Catálogo de fornecedores | `04 Catálogo de fornecedores OPME - 2 hospitais SP.csv` |
| Normas citadas | `05 Regras legais.md` |
| Programas de referência e testes | `Motor/` |
| Casos, gabaritos, saídas e registro das auditorias | `Exemplos/` |
| Casos em PDF e Word, para leitura | `Exemplos/Para ler/` |
| Tela clicável de demonstração | `Simulação/` |
| Instruções para o Claude Code | `CLAUDE.md` |

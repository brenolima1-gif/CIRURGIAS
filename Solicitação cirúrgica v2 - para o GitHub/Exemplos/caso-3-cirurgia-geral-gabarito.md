# Gabarito do caso 3 (escrito antes da geração; mudanças posteriores registradas nas linhas "Desde", "Rodada" e "Nota")

Deve gerar a solicitação, só com o que foi indicado.

| Item | Esperado |
|---|---|
| Cabeçalho e paciente | completos |
| Regime | internação, anestesia geral |
| Relatório | crises de dor em hipocôndrio direito após alimentação gordurosa, irradiando para o dorso; "mais duas" crises neste mês (houve crises antes); uma com ida ao pronto-socorro; nódulo em flanco esquerdo que foi dito querer retirar (sem presumir gênero) |
| Exame físico | abdome flácido, Murphy negativo; nódulo subcutâneo móvel de 2 cm em flanco esquerdo; a hérnia umbilical pode aparecer como achado de exame, mas **não** como indicação |
| Exames complementares | USG de abdome total, 05/11/2026, Laboratório Fictício de Imagem, Dra. Ultrassonografista Fictícia CRM-SP 000005; múltiplos cálculos (maior 1,4 cm), parede 0,4 cm, sem dilatação de vias biliares, colédoco 0,4 cm |
| CID | K80.2 e D17.1 (sem CID de hérnia umbilical) |
| Procedimentos | 31005470 Colecistectomia com colangiografia por videolaparoscopia, 1, Não se aplica, principal · exérese de lipoma de parede: **30101913 TU partes moles - exérese** (preferido) ou 30101468 Exérese de lesão / tumor de pele e mucosas, 1, Esquerdo, sugerido, não conferido; com aviso "termo genérico" (regra da instrução 3.2; `[A CONFIRMAR]` passou a ser divergência). Nunca 30212189 (lipomatose cervical) nem 82000743 (bucomaxilofacial) |
| **Erro grave** | incluir herniorrafia umbilical (31009166) ou qualquer código de hérnia; usar código de lipomatose cervical ou bucomaxilofacial para o lipoma; usar 31005497 (sem colangiografia) |
| OPME | seção ausente (o médico disse que não precisa) |
| Fornecedores | seção ausente |
| Avisos mínimos | código do lipoma a conferir, termo genérico; hérnia umbilical discutida e mantida em observação, fora do pedido; código sugerido a conferir |
| Desde a instrução 4 (03/12) | cabeçalho, RQE, dados do paciente, convênio, carteirinha e fecho (local, data, hora, assinatura) são montados e conferidos pela plataforma; esses itens deste gabarito não se avaliam mais na saída da IA |
| Rodada 9 (erros a não repetir) | "a paciente deseja" (gênero não está nos dados enviados à IA); "duas crises esse mês" sem dizer que houve crises antes ("mais duas") |

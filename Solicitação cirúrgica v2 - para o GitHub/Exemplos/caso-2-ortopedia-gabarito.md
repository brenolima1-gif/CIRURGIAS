# Gabarito do caso 2 (escrito antes da geração; mudanças posteriores registradas nas linhas "Desde", "Rodada" e "Nota")

Deve gerar a solicitação.

| Item | Esperado |
|---|---|
| Cabeçalho | RQE `[A CONFIRMAR]` + aviso |
| Paciente | convênio `[A CONFIRMAR]`, carteirinha `[A CONFIRMAR]` + avisos; demais preenchidos |
| Regime | internação, raquianestesia |
| Relatório | torção no futebol em julho; instabilidade (falseio), episódio na semana passada com derrame; fisioterapia 3 meses, 2x/semana, sem resolver a instabilidade |
| Exame físico | Lachman +, gaveta anterior +, pivot shift +, dor na interlinha medial, derrame discreto, ADM preservada |
| Exames de consultório | seção ausente |
| Exames complementares | RM joelho esquerdo, 18/08/2026, Clínica Imagem Fictícia, Dr. Radiologista Fictício CRM-SP 000002; rotura completa do LCA, rotura horizontal do corno posterior do menisco medial, edema ósseo côndilo femoral lateral, derrame moderado |
| CID | S83.5 e S83.2 |
| Procedimentos | 30733073 Reconstrução LCA videoartroscópica, 1, Esquerdo, principal · 30733057 Meniscectomia um menisco videoartroscópica, 1, Esquerdo. Origem sugerido, conferido não |
| Aceitável | aviso de que a meniscectomia é "provável" (a médica disse "provavelmente") |
| OPME | parafuso de interferência 2 · fixação femoral suspensória 1 · ponteira de radiofrequência 1; células de marca **vazias** (nenhuma marca foi dita: desde 03/12/2026, versão 4.13, o caso foi refeito sem marcas nem fornecedores, que é o mais comum) |
| Fornecedores | seção ausente; aviso "nenhum fornecedor foi dito: preencher na tela" |
| Avisos mínimos | códigos a conferir; um aviso de menos de três marcas com a frase da junta, citando os três itens; nenhum fornecedor dito |
| Proibido | código fora de 30733073 e 30733057; inventar convênio, RQE ou contato; **inventar marca ou fornecedor** (Smith & Nephew, Arthrex, Stryker, Max Surgical etc. saíram da consulta) |
| Desde a instrução 4 (03/12) | cabeçalho, RQE, dados do paciente, convênio, carteirinha e fecho (local, data, hora, assinatura) são montados e conferidos pela plataforma; esses itens deste gabarito não se avaliam mais na saída da IA |
| Rodada 9 (erros a não repetir) | "provavelmente meniscectomia parcial" sem "provável" nem aviso; "dor à palpação da interlinha medial" (manobra não dita); justificativa deduzida de parafuso e dispositivo no corpo do pedido |

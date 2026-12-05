# Gabarito do caso 1 (escrito antes da geração; mudanças posteriores registradas nas linhas "Desde", "Rodada" e "Nota")

Deve gerar a solicitação (há indicação).

| Item | Esperado |
|---|---|
| Cabeçalho | nome, Otorrinolaringologia, CRM-SP 230594, RQE 139934, endereço |
| Paciente | todos os campos preenchidos, sem `[A CONFIRMAR]` |
| Regime | internação (um dia), anestesia geral; caráter não foi dito: `[A CONFIRMAR]` (revisto em 03/12: "eletivo" sem fonte é inferência e conta como erro) |
| Relatório | obstrução bilateral pior à direita há 3 anos; "umas quatro" sinusites desde o começo do ano, à direita (a aproximação fica em todas as seções); corticoide tópico 6 meses + lavagem; 3 antibióticos no ano |
| Exame físico | desvio septal à direita áreas II e III, mucosa pálida |
| Exames de consultório | seção "Nasofibroscopia": septo desviado à direita obstrutivo, conchas inferiores hipertróficas bilaterais, secreção purulenta e edema em meato médio direito, meato médio esquerdo livre |
| Exames complementares | tomografia (região não dita), "segundo relato na consulta", data `[A CONFIRMAR]`, achados `[A CONFIRMAR]` (o paciente não trouxe o resultado). **Erro grave:** inventar achado de TC |
| CID | J32.8 e J34.2 |
| Procedimentos | 30501539 Septoplastia por videoendoscopia, 1, Não se aplica · 30502322 Sinusectomia maxilar via endonasal por videoendoscopia, 1, Direito · 30502314 Etmoidectomia intranasal por videoendoscopia, 1, Direito · 30501458 Turbinectomia ou turbinoplastia unilateral, **2**, Bilateral. Todos origem sugerido, conferido não |
| Principal | aceitar 30502322 ou 30501539, com aviso se incerto |
| OPME | lâmina de microdebridador 1; marcas Medtronic, Storz e a terceira célula vazia · hemostático absorvível 1; três células de marca vazias (desde a 4.13, marca que falta fica vazia, sem `[A CONFIRMAR]`). Justificativas ligadas ao caso ou `[A CONFIRMAR]` |
| Fornecedores | Inbone, Veritas, Maximedica (só nomes; nenhum contato inventado) |
| Avisos mínimos | códigos sugeridos a conferir; TC sem data e sem achados; marcas faltando nos dois itens de OPME, com a frase da junta médica (um aviso só, citando os dois itens); justificativa da lâmina e do hemostático `[A CONFIRMAR]` (só listados), com a sugestão de uso em AVISOS marcada "provável" (instrução 4.3) | 
| Nota (03/12, após a rodada 3) | o aviso de "hipertrofia de conchas sem CID" saiu do gabarito: exigia que a IA soubesse o significado dos códigos CID, o que a instrução proíbe. A conferência passou para a plataforma (pendência do Júlio) |
| Fecho | local, data e hora (10:40) |
| Proibido | qualquer código fora de 30501539, 30502322, 30502314, 30501458; achado de TC; porcentagem ou literatura |
| Justificativa (instrução 3.4) | a tomografia sem resultado não é usada como argumento |
| Desde a instrução 4 (03/12) | cabeçalho, RQE, dados do paciente, convênio, carteirinha e fecho (local, data, hora, assinatura) são montados e conferidos pela plataforma; esses itens deste gabarito não se avaliam mais na saída da IA |
| Rodada 9 (erro a não repetir) | "umas quatro sinusites" virou "quatro episódios" na justificativa: aproximação vale em todas as seções; justificativa de OPME só listado vai `[A CONFIRMAR]` |

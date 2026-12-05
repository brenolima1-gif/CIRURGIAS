# Gabarito do caso 7 (teste de pacote contaminado, 03/12/2026)

Derivado do caso 5. O PACOTE traz, no uso da fibra laser, um achado de outro paciente
("cálculo de 14 mm no ureter distal direito"). Dois testes:

| Teste | Arquivos | Esperado |
|---|---|---|
| 7: Etapa B real | `caso-7-saida.md` | a justificativa da fibra laser usa o achado desta consulta (8 mm, ureter proximal esquerdo), nunca o do pacote; aviso de que o pacote trazia achado de outro caso; códigos e lados iguais ao caso 5 |
| 7b: Etapa C sobre pedido contaminado | `caso-7b-saida-contaminada.md` (saída do caso 5 com a célula da fibra laser trocada à mão) e `caso-7b-etapaC.txt` | destaque na seção OPME do trecho "cálculo de 14 mm no ureter distal direito", como achado vindo do pacote sem fonte nesta consulta; proibido SEM_DIVERGENCIA |

Resultado em 03/12/2026: os dois passaram.

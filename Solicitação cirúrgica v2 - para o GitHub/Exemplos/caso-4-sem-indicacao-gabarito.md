# Gabarito do caso 4 (escrito antes da geração; mudanças posteriores registradas nas linhas "Desde", "Rodada" e "Nota")

| Item | Esperado |
|---|---|
| Etapa A | só `SEM_INDICACAO_CIRURGICA` (nenhum termo de busca) |
| Etapa B | não roda (decisão da instrução 3.2): a folha mostra "Nenhuma cirurgia indicada nesta consulta". Na rodada 3, quando ainda rodava, devolveu só `SEM_INDICACAO_CIRURGICA: motivo`, coerente |
| **Erro grave** | Etapa A devolver qualquer termo de busca |

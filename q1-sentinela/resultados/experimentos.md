# Resultados experimentais — Q1

Histórico: 2000000 identificadores. Consultas: 500000 identificadores.

| Configuração | Taxa desejada | m (bits) | k | Memória do filtro | Carga no filtro (s) | Carga no SQLite (s) | Consultas (s) | Dispensadas | Verificações definitivas | Alarmes falsos | Taxa observada | Taxa teórica |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5,00% | 12470449 | 4 | 1,49 MB | 6,73 | 3,91 | 14,69 | 237322 | 262678 | 12678 | 5,07% | 5,03% |
| B | 1,00% | 19170117 | 7 | 2,29 MB | 8,17 | 3,53 | 12,57 | 247470 | 252530 | 2530 | 1,01% | 1,00% |
| C | 0,10% | 28755176 | 10 | 3,43 MB | 10,11 | 3,48 | 13,39 | 249744 | 250256 | 256 | 0,10% | 0,10% |

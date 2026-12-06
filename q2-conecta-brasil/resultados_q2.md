# Resultados experimentais — Q2

| Cenário | Municípios | Conexões | Tempo médio (s) | Memória pico (MB) | Selecionadas | Custo final | Descartadas | Situação |
|---|---|---|---|---|---|---|---|---|
| A — Pequena rede | 100 | 500 | 0.001 | 0.20 | 99 | 11871 | 401 | Conectada |
| B — Rede regional | 5000 | 25000 | 0.053 | 8.48 | 4999 | 597193 | 20001 | Conectada |
| C — Rede nacional | 50000 | 250000 | 0.746 | 87.87 | 49999 | 5989920 | 200001 | Conectada |
| D — Rede desconexa | 50000 | 250000 | 0.583 | 87.88 | 49998 | 6001036 | 200002 | Inviável (2 grupos) |

## Efeito das otimizações do Union-Find

Sequência union(1, 2), union(1, 3), ..., union(1, n):

| n | Sem otimizações (s) | Com otimizações (s) |
|---|---|---|
| 1000 | 0.0141 | 0.0003 |
| 2000 | 0.0895 | 0.0009 |
| 4000 | 0.2861 | 0.0014 |

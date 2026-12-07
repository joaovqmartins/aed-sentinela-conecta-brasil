# Questão 1 — Operação Sentinela

Camada de verificação preliminar para identificadores suspeitos, com duas etapas:

1. **Filtro de Bloom** (implementado à mão): representação compacta dos identificadores históricos.
   Responde `DEFINITIVAMENTE_DESCONHECIDO` (dispensa a consulta) ou `POSSIVELMENTE_CONHECIDO`.
   Pode gerar alarmes falsos, mas **nunca** descarta um identificador que esteja no histórico.
2. **Verificação definitiva em SQLite**: os identificadores `POSSIVELMENTE_CONHECIDO` são
   confirmados numa tabela indexada (`PRIMARY KEY`), gravada em disco.

> Todos os comandos abaixo devem ser executados **dentro da pasta `q1-sentinela/`**.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `bloom.py` | Dimensionamento (`m`, `k`), funções de hash, vetor de bits e a classe `FiltroBloom` |
| `repositorio.py` | Repositório histórico em SQLite (verificação definitiva) |
| `sentinela.py` | Programa principal: carga, consultas, saída e relatório de execução |
| `gerar_dados.py` | Gerador de `historico.txt` e `consultas.txt` |
| `test_bloom.py` | Testes do filtro de Bloom |
| `test_sentinela.py` | Testes de ponta a ponta do programa principal |
| `experimentos.py` | Experimentos das configurações A (5%), B (1%) e C (0,1%) |
| `resultados/experimentos.md` | Tabela com os resultados dos experimentos |
| `relatorio/relatorio_q1.pdf` | Relatório técnico (fonte editável em `relatorio/relatorio_q1.html`) |

## 1. Gerar os dados de teste

```powershell
python gerar_dados.py
```

Cria `dados/historico.txt` (2.000.000 ids únicos) e `dados/consultas.txt` (500.000 ids, metade
presentes no histórico). Opções: `--n-historico`, `--n-consultas`, `--fracao-conhecidos`
(padrão 0.5), `--seed` (padrão 42) e `--pasta` (padrão `dados`).

## 2. Executar

```powershell
python sentinela.py
```

Com os padrões, lê `dados/historico.txt` e `dados/consultas.txt`, grava a classificação de cada
consulta em `resultados/saida.txt` e o relatório de execução em `resultados/relatorio.txt`
(também impresso na tela).

Usando outros arquivos e outra configuração, sem alterar o código:

```powershell
python sentinela.py --historico historico.txt --consultas consultas.txt --n-esperado 2000000 --taxa-fp 0.001
```

| Opção | Padrão | Descrição |
|---|---|---|
| `--historico ARQ` | `dados/historico.txt` | Identificadores históricos (um por linha) |
| `--consultas ARQ` | `dados/consultas.txt` | Identificadores a consultar (um por linha) |
| `--n-esperado N` | `2000000` | Quantidade esperada de registros (RF02) |
| `--taxa-fp P` | `0.01` | Taxa máxima desejada de alarmes falsos, entre 0 e 1 (RF02) |
| `--saida ARQ` | `resultados/saida.txt` | Arquivo com a classificação de cada consulta |
| `--relatorio ARQ` | `resultados/relatorio.txt` | Relatório de execução (RF08) |
| `--banco ARQ` | `dados/historico.db` | Arquivo do banco SQLite (recriado a cada execução) |
| `--consulta ID` | — | Consulta individual: classifica um único id e imprime na tela |

Consulta individual (RF04):

```powershell
python sentinela.py --consulta USR-8F31A92C
```

## Saída

Um bloco por identificador, separado por linha em branco, no formato do enunciado (UTF-8):

```
USR-92AC110F
Classificação: POSSIVELMENTE_CONHECIDO
Verificação definitiva: ENCONTRADO

USR-00000001
Classificação: DEFINITIVAMENTE_DESCONHECIDO
Verificação definitiva: DISPENSADA
```

O relatório de execução traz a configuração (`n`, taxa, `m`, `k`), a memória do filtro, os tempos
de carga e de consulta, a quantidade de consultas processadas, dispensadas, verificações
definitivas, alarmes falsos e as taxas observada e teórica de alarmes falsos.

A taxa observada é `alarmes falsos / consultas com identificadores desconhecidos`, em que os
desconhecidos são as consultas dispensadas mais os alarmes falsos (o filtro não tem falsos negativos).

## Testes automatizados

```powershell
python -m unittest -v
```

## Experimentos

```powershell
python experimentos.py
```

Gera os dados (se ainda não existirem), roda as configurações A, B e C sobre 2.000.000 de
registros e 500.000 consultas e grava a tabela em `resultados/experimentos.md`. Leva alguns minutos.

## Passo a passo: comandos usados para rodar e testar

Sequência seguida durante o desenvolvimento, na ordem em que cada parte foi construída.
Cada passo tem o comando e o que ele deve mostrar (checkpoint).

**Passo 1 — Dimensionamento do filtro** para as três configurações do enunciado (n = 2.000.000):

```powershell
python -c "from bloom import calcular_m, calcular_k; [print(p, calcular_m(2000000, p), calcular_k(calcular_m(2000000, p), 2000000)) for p in (0.05, 0.01, 0.001)]"
```

Deve mostrar `0.05 12470449 4`, `0.01 19170117 7` e `0.001 28755176 10` (m em bits e k).

**Passo 2 — Testes do filtro de Bloom** (todos devem terminar em `OK`):

```powershell
python -m unittest test_bloom -v
```

**Passo 3 — Dados pequenos para testar rápido** (1.000 ids no histórico, 200 consultas, metade conhecida):

```powershell
python gerar_dados.py --n-historico 1000 --n-consultas 200
```

**Passo 4 — Programa completo com os dados pequenos:**

```powershell
python sentinela.py --n-esperado 1000
```

Deve mostrar `Consultas processadas: 200`, `Encontrados no histórico: 100`, a taxa observada perto de 1%
e gravar `resultados/saida.txt` e `resultados/relatorio.txt`.

**Passo 5 — Consulta individual** (troque pelo id que quiser; para pegar um id do histórico, use
`Get-Content dados\historico.txt -TotalCount 1`):

```powershell
python sentinela.py --n-esperado 1000 --consulta USR-00000001
```

Um id que não está no histórico deve sair como `DEFINITIVAMENTE_DESCONHECIDO` / `DISPENSADA`
(ou, raramente, `POSSIVELMENTE_CONHECIDO` / `NÃO_ENCONTRADO`); um id do histórico, como
`POSSIVELMENTE_CONHECIDO` / `ENCONTRADO`.

**Passo 6 — Prova de que não há falsos negativos (RF06):** consulta todos os ids do próprio histórico:

```powershell
python sentinela.py --n-esperado 1000 --consultas dados/historico.txt
```

Deve mostrar `Consultas dispensadas: 0` e `Encontrados no histórico: 1000`.

**Passo 7 — Parâmetro inválido** (deve terminar com erro: `--taxa-fp deve estar entre 0 e 1`):

```powershell
python sentinela.py --taxa-fp 0
```

**Passo 8 — Dados no tamanho do enunciado e execução completa** (2.000.000 + 500.000; leva cerca de 30 s):

```powershell
python gerar_dados.py
python sentinela.py --taxa-fp 0.01
```

**Passo 9 — Todos os testes automatizados:**

```powershell
python -m unittest -v
```

**Passo 10 — Experimentos A, B e C** (gera `resultados/experimentos.md`; leva alguns minutos):

```powershell
python experimentos.py
```

**Com arquivos de outro lugar** (por exemplo, os arquivos do professor):

```powershell
python sentinela.py --historico C:\caminho\historico.txt --consultas C:\caminho\consultas.txt --n-esperado 2000000 --taxa-fp 0.01
```

## Dimensionamento e complexidade

- `m = ⌈−n · ln(p) / (ln 2)²⌉` bits e `k = round((m / n) · ln 2)` funções de hash.
- As `k` posições vêm de um único hash `blake2b` de 128 bits (*double hashing*: `h1 + i·h2 mod m`).
- **Inserção e consulta no filtro:** O(k). **Espaço do filtro:** O(m) bits.
- **Verificação definitiva:** O(log n) por consulta (índice B-tree do SQLite).

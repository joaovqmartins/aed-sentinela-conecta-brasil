# Questão 2 — Operação Conecta Brasil

Seleciona as conexões de fibra óptica que interligam todos os municípios com o **menor custo total**
(Árvore Geradora Mínima), usando o **algoritmo de Kruskal** com uma estrutura **Union-Find**
implementada à mão (compressão de caminho + união por tamanho).

> Todos os comandos abaixo devem ser executados **dentro da pasta `q2-conecta-brasil/`**.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `union_find.py` | Estrutura Union-Find: `find`, `union`, `conectados` e contagem de grupos |
| `conecta.py` | Programa principal: leitura, Kruskal, relatório, histórico e consultas |
| `gerar_rede.py` | Gerador de redes de teste (conexas ou desconexas) |
| `test_conectar.py` | Testes automatizados |
| `experimentos.py` | Experimentos dos cenários A, B e C + rede desconexa |
| `exemplo.txt` | Rede do exemplo do enunciado (7 municípios, 11 conexões) |
| `esperado.txt` | Saída esperada do exemplo, copiada do enunciado |
| `desconexa.txt` | Rede pequena propositalmente desconectada |
| `resultados_q2.md` | Tabela com os resultados dos experimentos |
| `relatorio/relatorio_q2.pdf` | Relatório técnico (fonte editável em `relatorio/relatorio_q2.html`) |

## Formato de entrada

```
N M
A B C
A B C
...
```

`N` municípios (numerados de 1 a N), `M` conexões possíveis; cada linha seguinte é uma conexão
entre `A` e `B` com custo inteiro positivo `C`.

## Como executar

```powershell
python conecta.py exemplo.txt
```

O relatório é impresso na tela e gravado em `saida.txt`; a evolução da rede é gravada em `historico.txt`.

Opções:

| Opção | Padrão | Descrição |
|---|---|---|
| `rede` | — | Arquivo de entrada (obrigatório) |
| `--saida ARQ` | `saida.txt` | Arquivo do relatório |
| `--historico ARQ` | `historico.txt` | Arquivo do histórico de conexões |
| `--consulta A B` | — | Verifica se A e B estão conectados (RF10); pode ser repetida |

Exemplo com consultas de conectividade:

```powershell
python conecta.py desconexa.txt --consulta 1 3 --consulta 1 6
```

```
Consulta: 1 - 3 | CONECTADOS
Consulta: 1 - 6 | NÃO CONECTADOS
```

## Saída

Para o exemplo do enunciado, a saída é idêntica à apresentada no enunciado
(`esperado.txt`), terminando em `Situação: REDE COMPLETAMENTE CONECTADA`.

Quando a rede não pode ser totalmente interligada, o relatório lista as conexões escolhidas e
os grupos que ficaram isolados (o enunciado não define esse formato; este foi o adotado):

```
Situação: REDE INVIÁVEL

Grupos isolados: 3
Grupo 1: 1, 2, 3
Grupo 2: 4, 5
Grupo 3: 6
```

Nesse caso a economia não é exibida, pois o RF09 só a exige quando a rede completa é viável.

## Decisões de implementação

- **Desempate:** conexões de mesmo custo são escolhidas na ordem em que aparecem no arquivo
  (ordenação por `(custo, posição no arquivo)`). O custo total mínimo é o mesmo para qualquer desempate.
- **Ordem das cidades:** cada conexão é impressa como `A - B`, na ordem em que veio no arquivo.
- **Laços** (`A A C`) são ignorados na seleção.
- **Conexões duplicadas** são tratadas naturalmente: a segunda cópia ligaria cidades do mesmo grupo e é descartada.
- **Custo de todas as conexões** soma todas as `M` linhas do arquivo, como no exemplo do enunciado (88).
- O processamento para assim que resta um único grupo.

## Gerar dados de teste

```powershell
python gerar_rede.py 5000 25000 rede_b.txt
python gerar_rede.py 1000 5000 rede_desconexa.txt --desconexa
```

Opções: `--semente` (padrão 42; mesma semente gera o mesmo arquivo), `--custo-max` (padrão 1000) e
`--desconexa` (divide as cidades em dois blocos sem ligação entre si). Redes conexas são geradas
criando primeiro uma árvore que liga todas as cidades e, depois, conexões aleatórias.

## Testes automatizados

```powershell
python -m unittest -v
```

Cobrem: operações do Union-Find, exemplo do enunciado (saída idêntica), histórico, rede de uma
cidade, redes desconectadas, cidade sem conexões, conexões de mesmo custo, laços, duplicadas e
uma comparação com força bruta em 300 redes pequenas aleatórias.

## Experimentos

```powershell
python experimentos.py
```

Gera os cenários A (100/500), B (5.000/25.000), C (50.000/250.000) e D (rede desconexa
50.000/250.000), mede tempo e memória e grava a tabela em `resultados_q2.md`.

## Passo a passo: comandos usados para rodar e testar

Sequência seguida durante o desenvolvimento, na ordem em que cada parte foi construída.
Cada passo tem o comando e o que ele deve mostrar (checkpoint).

**Passo 1 — Union-Find.** Roda o teste manual do fim de `union_find.py`
(`union(1,2)`, `union(3,4)`, `union(2,4)`, depois as consultas):

```powershell
python union_find.py
```

Deve mostrar `True`, `True`, `True` (as três uniões), `True` (1 e 3 conectados), `False` (1 e 5 não),
`2` (grupos restantes) e `False` (`union(1,4)` não une nada).

**Passo 2 — Leitura, Kruskal e relatório com o exemplo do enunciado:**

```powershell
python conecta.py exemplo.txt
```

Deve listar 6 conexões (6-7, 5-6, 1-3, 4-5, 3-4, 1-2), `Custo total: 33`, `Economia percentual: 62,50%`
e `Situação: REDE COMPLETAMENTE CONECTADA`.

**Passo 3 — Conferir que a saída é idêntica à do enunciado** (sem nenhuma diferença, o comando não mostra nada):

```powershell
Compare-Object (Get-Content saida.txt) (Get-Content esperado.txt)
```

**Passo 4 — Opções da linha de comando:**

```powershell
python conecta.py -h
```

**Passo 5 — Rede inviável e consultas de conectividade (RF08 e RF10):**

```powershell
python conecta.py desconexa.txt --consulta 1 3 --consulta 1 4 --consulta 6 6
```

Deve mostrar `Situação: REDE INVIÁVEL`, os grupos `1, 2, 3`, `4, 5` e `6`, e as consultas
`1 - 3 | CONECTADOS`, `1 - 4 | NÃO CONECTADOS` e `6 - 6 | CONECTADOS`.

**Passo 6 — Município fora do intervalo** (deve terminar com erro: `município fora do intervalo 1..7`):

```powershell
python conecta.py exemplo.txt --consulta 1 99
```

**Passo 7 — Gerar redes e rodar os cenários:**

```powershell
python gerar_rede.py 5 8 teste_pequeno.txt
python gerar_rede.py 100 500 cenario_a.txt --semente 1
python gerar_rede.py 5000 25000 cenario_b.txt --semente 2
python gerar_rede.py 50000 250000 cenario_c.txt --semente 3
python conecta.py cenario_c.txt --saida saida_c.txt
python gerar_rede.py 1000 3000 desconexa_grande.txt --desconexa --semente 4
python conecta.py desconexa_grande.txt
```

O cenário C deve terminar em cerca de 1 segundo com 49.999 conexões selecionadas; a rede
`desconexa_grande.txt` deve terminar como `REDE INVIÁVEL` com 2 grupos.

**Passo 8 — Testes automatizados** (todos devem terminar em `OK`):

```powershell
python -m unittest -v
```

**Passo 9 — Experimentos** (gera `resultados_q2.md`):

```powershell
python experimentos.py
```

## Complexidade

- **Tempo:** O(M log M) para ordenar as conexões + O(M · α(N)) para as operações do Union-Find
  → **O(M log M)** no total.
- **Espaço:** O(N + M).

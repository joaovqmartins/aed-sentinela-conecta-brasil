# Projeto Final — Algoritmos e Estruturas de Dados

Repositório com as duas questões do projeto final da disciplina de Algoritmos e Estruturas de Dados.

| Questão | Problema | Estrutura / Algoritmo |
|---|---|---|
| [Q1 — Operação Sentinela](q1-sentinela/) | Descartar rapidamente, entre milhões de consultas, os identificadores que certamente não estão no histórico | Filtro de Bloom + verificação definitiva em SQLite |
| [Q2 — Operação Conecta Brasil](q2-conecta-brasil/) | Escolher as conexões de fibra óptica que interligam todos os municípios com o menor custo total | Árvore Geradora Mínima (Kruskal) + Union-Find |

## Estrutura do repositório

```
aed-sentinela-conecta-brasil/
├── q1-sentinela/        # Questão 1 — código, testes, gerador de dados e experimentos
├── q2-conecta-brasil/   # Questão 2 — código, testes, gerador de dados e experimentos
└── README.md
```

Cada pasta tem seu próprio README com as instruções detalhadas.

## Requisitos

- Python 3.10 ou superior
- Apenas a biblioteca padrão (nenhuma dependência externa para instalar)

## Execução rápida

Questão 1:

```powershell
cd q1-sentinela
python gerar_dados.py
python sentinela.py
```

Questão 2:

```powershell
cd q2-conecta-brasil
python conecta.py exemplo.txt
```

Testes (dentro de cada pasta):

```powershell
python -m unittest -v
```

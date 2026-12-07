"""Experimentos da Q2: tempo, memória e resultados de cada cenário."""
import os
import random
import time
import tracemalloc

from conecta import kruskal, ler_rede, listar_grupos, montar_relatorio
from gerar_rede import gerar_conexoes

CENARIOS = [
    # (nome,                 n,      m,       desconexa, semente, arquivo)
    ("A — Pequena rede",     100,    500,     False,     1,       "cenario_a.txt"),
    ("B — Rede regional",    5000,   25000,   False,     2,       "cenario_b.txt"),
    ("C — Rede nacional",    50000,  250000,  False,     3,       "cenario_c.txt"),
    ("D — Rede desconexa",   50000,  250000,  True,      4,       "cenario_d.txt"),
]
REPETICOES = 3


def gerar_arquivo(arquivo, n, m, desconexa, semente):
    """Gera o arquivo de entrada do cenário (mesma semente = mesmo arquivo)."""
    random.seed(semente)
    conexoes = gerar_conexoes(n, m, desconexa, 1000)
    linhas = [f"{n} {m}"] + [f"{a} {b} {custo}" for a, b, custo in conexoes]
    with open(arquivo, "w", encoding="utf-8", newline="\n") as saida:
        saida.write("\n".join(linhas) + "\n")


def processar(arquivo):
    """Faz o processamento completo: leitura, Kruskal, grupos e relatório."""
    n, m, conexoes = ler_rede(arquivo)
    selecionadas, custo_total, custo_todas, uf = kruskal(n, conexoes)
    grupos = listar_grupos(n, uf)
    montar_relatorio(n, m, selecionadas, custo_total, custo_todas, grupos)
    return m, selecionadas, custo_total, grupos


def medir_tempo(arquivo):
    """Tempo médio, em segundos, de REPETICOES execuções."""
    tempos = []
    for _ in range(REPETICOES):
        inicio = time.perf_counter()
        processar(arquivo)
        tempos.append(time.perf_counter() - inicio)
    return sum(tempos) / len(tempos)


def medir_memoria(arquivo):
    """Pico de memória, em MB, alocada pelo Python durante o processamento."""
    tracemalloc.start()
    processar(arquivo)
    atual, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return pico / (1024 * 1024)


# ---------- Efeito das otimizações do Union-Find (item d do relatório) ----------

class UnionFindIngenuo:
    """Union-Find SEM compressão de caminho e SEM união por tamanho (só para comparar)."""

    def __init__(self, n):
        self.pai = list(range(n + 1))

    def find(self, x):
        while self.pai[x] != x:
            x = self.pai[x]
        return x

    def union(self, a, b):
        ra = self.find(a)
        rb = self.find(b)
        if ra == rb:
            return False
        self.pai[ra] = rb
        return True


def tempo_pior_caso(classe, n):
    """Tempo de union(1, 2), union(1, 3), ..., union(1, n): o pior caso da versão ingênua."""
    uf = classe(n)
    inicio = time.perf_counter()
    for cidade in range(2, n + 1):
        uf.union(1, cidade)
    return time.perf_counter() - inicio


def main():
    from union_find import UnionFind

    linhas = ["# Resultados experimentais — Q2", "",
              "| Cenário | Municípios | Conexões | Tempo médio (s) | Memória pico (MB) "
              "| Selecionadas | Custo final | Descartadas | Situação |",
              "|---|---|---|---|---|---|---|---|---|"]

    for nome, n, m, desconexa, semente, arquivo in CENARIOS:
        print(f"Gerando e medindo {nome}...")
        gerar_arquivo(arquivo, n, m, desconexa, semente)
        tempo = medir_tempo(arquivo)
        memoria = medir_memoria(arquivo)
        m, selecionadas, custo_total, grupos = processar(arquivo)
        descartadas = m - len(selecionadas)
        if len(grupos) == 1:
            situacao = "Conectada"
        else:
            situacao = f"Inviável ({len(grupos)} grupos)"
        linhas.append(f"| {nome} | {n} | {m} | {tempo:.3f} | {memoria:.2f} "
                      f"| {len(selecionadas)} | {custo_total} | {descartadas} | {situacao} |")

    print("Medindo o efeito das otimizações...")
    linhas += ["", "## Efeito das otimizações do Union-Find", "",
               "Sequência union(1, 2), union(1, 3), ..., union(1, n):", "",
               "| n | Sem otimizações (s) | Com otimizações (s) |", "|---|---|---|"]
    for n in [1000, 2000, 4000]:
        ingenuo = tempo_pior_caso(UnionFindIngenuo, n)
        otimizado = tempo_pior_caso(UnionFind, n)
        linhas.append(f"| {n} | {ingenuo:.4f} | {otimizado:.4f} |")

    texto = "\n".join(linhas) + "\n"
    print()
    print(texto)
    os.makedirs("resultados", exist_ok=True)
    with open(os.path.join("resultados", "resultados_q2.md"), "w", encoding="utf-8", newline="\n") as saida:
        saida.write(texto)
    print("Resultados salvos em resultados/resultados_q2.md")


if __name__ == "__main__":
    main()
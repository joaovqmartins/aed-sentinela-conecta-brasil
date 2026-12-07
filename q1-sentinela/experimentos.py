"""Experimentos da Q1: compara as configurações A (5%), B (1%) e C (0,1%) em escala real."""

import os
import subprocess
import sys

from bloom import FiltroBloom
from repositorio import RepositorioSQLite
from sentinela import carregar_historico, formatar_bytes, porcentagem, processar_consultas

PASTA = os.path.dirname(os.path.abspath(__file__))
HISTORICO = os.path.join(PASTA, "dados", "historico.txt")
CONSULTAS = os.path.join(PASTA, "dados", "consultas.txt")
BANCO = os.path.join(PASTA, "dados", "experimento.db")
SAIDA = os.path.join(PASTA, "resultados", "saida_experimento.txt")
RESULTADO = os.path.join(PASTA, "resultados", "experimentos.md")

N_HISTORICO = 2_000_000
N_CONSULTAS = 500_000

CONFIGURACOES = [
    ("A", 0.05),
    ("B", 0.01),
    ("C", 0.001),
]


def gerar_dados():
    """Gera historico.txt e consultas.txt com a semente fixa do gerador (sempre os mesmos dados)."""
    print("Gerando dados de teste...", flush=True)
    subprocess.run([sys.executable, os.path.join(PASTA, "gerar_dados.py"),
                    "--n-historico", str(N_HISTORICO), "--n-consultas", str(N_CONSULTAS),
                    "--pasta", os.path.join(PASTA, "dados")], check=True)


def rodar_configuracao(taxa_fp):
    """Roda o fluxo completo (carga + consultas) e devolve as métricas da configuração."""
    filtro = FiltroBloom(N_HISTORICO, taxa_fp)
    repositorio = RepositorioSQLite(BANCO)
    estatisticas = {"consultas": 0, "dispensadas": 0, "verificacoes": 0,
                    "encontrados": 0, "falsos_alarmes": 0}

    tempo_filtro, tempo_banco, _ = carregar_historico(HISTORICO, filtro, repositorio)
    tempo_consultas = processar_consultas(CONSULTAS, SAIDA, filtro, repositorio, estatisticas)
    repositorio.fechar()

    desconhecidos = estatisticas["dispensadas"] + estatisticas["falsos_alarmes"]
    return {
        "m": filtro.m,
        "k": filtro.k,
        "memoria": filtro.memoria_bytes(),
        "tempo_filtro": tempo_filtro,
        "tempo_banco": tempo_banco,
        "tempo_consultas": tempo_consultas,
        "dispensadas": estatisticas["dispensadas"],
        "verificacoes": estatisticas["verificacoes"],
        "falsos_alarmes": estatisticas["falsos_alarmes"],
        "desconhecidos": desconhecidos,
        "taxa_teorica": filtro.taxa_fp_teorica(),
    }


def segundos(valor):
    return f"{valor:.2f}".replace(".", ",")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if not (os.path.exists(HISTORICO) and os.path.exists(CONSULTAS)):
        gerar_dados()

    linhas = [
        "# Resultados experimentais — Q1",
        "",
        f"Histórico: {N_HISTORICO} identificadores. Consultas: {N_CONSULTAS} identificadores.",
        "",
        "| Configuração | Taxa desejada | m (bits) | k | Memória do filtro "
        "| Carga no filtro (s) | Carga no SQLite (s) | Consultas (s) "
        "| Dispensadas | Verificações definitivas | Alarmes falsos "
        "| Taxa observada | Taxa teórica |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]

    for nome, taxa_fp in CONFIGURACOES:
        print(f"Rodando configuração {nome} ({porcentagem(taxa_fp, 1)})...", flush=True)
        r = rodar_configuracao(taxa_fp)
        linhas.append(
            f"| {nome} | {porcentagem(taxa_fp, 1)} | {r['m']} | {r['k']} "
            f"| {formatar_bytes(r['memoria'])} "
            f"| {segundos(r['tempo_filtro'])} | {segundos(r['tempo_banco'])} "
            f"| {segundos(r['tempo_consultas'])} "
            f"| {r['dispensadas']} | {r['verificacoes']} | {r['falsos_alarmes']} "
            f"| {porcentagem(r['falsos_alarmes'], r['desconhecidos'])} "
            f"| {porcentagem(r['taxa_teorica'], 1)} |"
        )

    texto = "\n".join(linhas) + "\n"
    os.makedirs(os.path.dirname(RESULTADO), exist_ok=True)
    with open(RESULTADO, "w", encoding="utf-8", newline="\n") as arquivo:
        arquivo.write(texto)
    print()
    print(texto)
    print(f"Tabela gravada em {RESULTADO}")


if __name__ == "__main__":
    main()
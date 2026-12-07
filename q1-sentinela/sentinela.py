"""Operação Sentinela: classifica identificadores com Filtro de Bloom + SQLite."""

import argparse
import os
import sys
import time

from bloom import FiltroBloom
from repositorio import TAMANHO_LOTE, RepositorioSQLite

# Textos copiados do enunciado: um erro de digitação aqui zera a questão.
POSSIVELMENTE_CONHECIDO = "POSSIVELMENTE_CONHECIDO"
DEFINITIVAMENTE_DESCONHECIDO = "DEFINITIVAMENTE_DESCONHECIDO"
ENCONTRADO = "ENCONTRADO"
NAO_ENCONTRADO = "NÃO_ENCONTRADO"
DISPENSADA = "DISPENSADA"


def ler_ids(caminho):
    """Lê um id por linha, sem carregar o arquivo inteiro na memória."""
    with open(caminho, encoding="utf-8") as arquivo:
        for linha in arquivo:
            identificador = linha.strip()
            if identificador:
                yield identificador


def carregar_historico(caminho, filtro, repositorio):
    """Insere cada id no filtro e no SQLite. Devolve (tempo_filtro, tempo_banco)."""
    tempo_filtro = tempo_banco = 0.0
    lote = []
    for identificador in ler_ids(caminho):
        inicio = time.perf_counter()
        filtro.adicionar(identificador)
        tempo_filtro += time.perf_counter() - inicio

        lote.append(identificador)
        if len(lote) == TAMANHO_LOTE:
            inicio = time.perf_counter()
            repositorio.inserir_lote(lote)
            tempo_banco += time.perf_counter() - inicio
            lote = []

    inicio = time.perf_counter()
    if lote:                                   # o último lote, que não completou 50 mil
        repositorio.inserir_lote(lote)
    repositorio.confirmar()
    tempo_banco += time.perf_counter() - inicio
    return tempo_filtro, tempo_banco


def classificar(identificador, filtro, repositorio, estatisticas):
    """Devolve (classificação, verificação definitiva) de um id e atualiza os contadores."""
    estatisticas["consultas"] += 1
    if not filtro.contem(identificador):
        estatisticas["dispensadas"] += 1
        return DEFINITIVAMENTE_DESCONHECIDO, DISPENSADA

    estatisticas["verificacoes"] += 1
    if repositorio.existe(identificador):
        estatisticas["encontrados"] += 1
        return POSSIVELMENTE_CONHECIDO, ENCONTRADO

    estatisticas["falsos_alarmes"] += 1
    return POSSIVELMENTE_CONHECIDO, NAO_ENCONTRADO


def formatar_bloco(identificador, classificacao, verificacao):
    return (f"{identificador}\n"
            f"Classificação: {classificacao}\n"
            f"Verificação definitiva: {verificacao}\n")


def processar_consultas(caminho_consultas, caminho_saida, filtro, repositorio, estatisticas):
    """Classifica cada id do arquivo e grava a saída. Devolve o tempo gasto."""
    pasta = os.path.dirname(caminho_saida)
    if pasta:
        os.makedirs(pasta, exist_ok=True)
    inicio = time.perf_counter()
    with open(caminho_saida, "w", encoding="utf-8", newline="\n") as saida:
        primeiro = True
        for identificador in ler_ids(caminho_consultas):
            classificacao, verificacao = classificar(identificador, filtro, repositorio, estatisticas)
            if not primeiro:
                saida.write("\n")              # linha em branco ENTRE os blocos
            saida.write(formatar_bloco(identificador, classificacao, verificacao))
            primeiro = False
    return time.perf_counter() - inicio


def criar_parser():
    parser = argparse.ArgumentParser(description="Operação Sentinela: Filtro de Bloom + SQLite.")
    parser.add_argument("--historico", default="dados/historico.txt")
    parser.add_argument("--consultas", default="dados/consultas.txt")
    parser.add_argument("--n-esperado", type=int, default=2_000_000)
    parser.add_argument("--taxa-fp", type=float, default=0.01)
    parser.add_argument("--saida", default="resultados/saida.txt")
    parser.add_argument("--banco", default="dados/historico.db")
    parser.add_argument("--consulta", help="classifica um único id e imprime na tela")
    return parser


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = criar_parser()
    args = parser.parse_args()

    if not os.path.exists(args.historico):
        parser.error(f"arquivo não encontrado: {args.historico}")
    if not args.consulta and not os.path.exists(args.consultas):
        parser.error(f"arquivo não encontrado: {args.consultas}")
    if args.n_esperado <= 0:
        parser.error("--n-esperado deve ser maior que zero")
    if not 0 < args.taxa_fp < 1:
        parser.error("--taxa-fp deve estar entre 0 e 1 (exclusivo)")

    filtro = FiltroBloom(args.n_esperado, args.taxa_fp)
    repositorio = RepositorioSQLite(args.banco)
    estatisticas = {"consultas": 0, "dispensadas": 0, "verificacoes": 0,
                    "encontrados": 0, "falsos_alarmes": 0}

    tempo_filtro, tempo_banco = carregar_historico(args.historico, filtro, repositorio)

    if args.consulta:
        identificador = args.consulta.strip()
        classificacao, verificacao = classificar(identificador, filtro, repositorio, estatisticas)
        print(formatar_bloco(identificador, classificacao, verificacao), end="")
    else:
        tempo_consultas = processar_consultas(args.consultas, args.saida, filtro,
                                              repositorio, estatisticas)
        print(f"Saída gravada em {args.saida}")
        print(f"Tempos: filtro {tempo_filtro:.2f} s | banco {tempo_banco:.2f} s | "
              f"consultas {tempo_consultas:.2f} s")
        print(estatisticas)

    repositorio.fechar()


if __name__ == "__main__":
    main()

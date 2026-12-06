"""Gera os arquivos de teste da Q1: historico.txt e consultas.txt."""

import argparse
import os
import random


def formatar_id(numero):
    return f"USR-{numero:08X}"

def gravar(caminho, ids):
    with open(caminho, "w", encoding="utf-8", newline="\n") as arquivo:
        for identificador in ids:
            arquivo.write(identificador + "\n")

def main():
    parser = argparse.ArgumentParser(description="Gera dados de teste da Operação Sentinela.")
    parser.add_argument("--n-historico", type=int, default=2_000_000)
    parser.add_argument("--n-consultas", type=int, default=500_000)
    parser.add_argument("--fracao-conhecidos", type=float, default=0.5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--pasta", default="dados")
    args = parser.parse_args()

    if not 0.0 <= args.fracao_conhecidos <= 1.0:
        parser.error("--fracao-conhecidos deve estar entre 0 e 1")

    n_conhecidos = round(args.n_consultas * args.fracao_conhecidos)
    n_conhecidos = min(n_conhecidos, args.n_historico)
    n_desconhecidos = args.n_consultas - n_conhecidos

    gerador = random.Random(args.seed)

    numeros = gerador.sample(range(16 ** 8), args.n_historico + n_desconhecidos)
    historico = [formatar_id(x) for x in numeros[:args.n_historico]]
    desconhecidos = [formatar_id(x) for x in numeros[args.n_historico:]]

    consultas = gerador.sample(historico, n_conhecidos) + desconhecidos
    gerador.shuffle(consultas)

    os.makedirs(args.pasta, exist_ok=True)
    gravar(os.path.join(args.pasta, "historico.txt"), historico)
    gravar(os.path.join(args.pasta, "consultas.txt"), consultas)

    print(f"historico.txt: {len(historico):,} ids")
    print(f"consultas.txt: {len(consultas):,} ids "
          f"({n_conhecidos:,} conhecidos, {n_desconhecidos:,} desconhecidos)")


if __name__ == "__main__":
    main()
import argparse
import random


def sortear_par(inicio, fim):
    """Sorteia duas cidades diferentes no intervalo [inicio, fim]."""
    a = random.randint(inicio, fim)
    b = random.randint(inicio, fim)
    while b == a:
        b = random.randint(inicio, fim)
    return a, b 

def gerar_conexoes(n, m, desconexa, custo_max):
    """Gera m conexões (a, b, custo) entre as cidades 1..n."""
    if desconexa:
        meio = n // 2
        blocos = [(1, meio), (meio + 1, n)]
    else:
        blocos = [(1, n)]

    conexoes = []

    for inicio, fim in blocos:
        for cidade in range(inicio + 1, fim + 1):
            vizinha = random.randint(inicio, cidade - 1)
            conexoes.append((cidade, vizinha, random.randint(1, custo_max)))

    while len(conexoes) < m:
        inicio, fim = random.choice(blocos)
        a, b = sortear_par(inicio, fim)
        conexoes.append((a, b, random.randint(1, custo_max)))

    random.shuffle(conexoes)
    return conexoes

def main():
    parser = argparse.ArgumentParser(description="Gera redes de teste para o Conecta Brasil.")
    parser.add_argument("n", type=int, help="quantidade de municípios")
    parser.add_argument("m", type=int, help="quantidade de conexões")
    parser.add_argument("saida", help="arquivo a ser gerado")
    parser.add_argument("--desconexa", action="store_true", 
                        help="gera uma rede com dois grupos sem ligação entre si")
    parser.add_argument("--semente", type=int, default=42, 
                        help="semente do sorteio (mesma semente = mesmo arquivo)")
    parser.add_argument("--custo-max", type=int, default=1000, 
                        help="maior custo possível de uma conexão (padrão: 1000)")
    args = parser.parse_args()

    minimo_cidades = 4 if args.desconexa else 2
    minimo_conexoes = args.n - 2 if args.desconexa else args.n - 1

    if args.n < minimo_cidades:
        parser.error(f"são necessários pelo menos {minimo_cidades} municípios")
    if args.m < minimo_conexoes:
        parser.error(f"são necessárias pelo menos {minimo_conexoes} conexões")

    random.seed(args.semente)
    conexoes = gerar_conexoes(args.n, args.m, args.desconexa, args.custo_max)

    linhas = [f"{args.n} {args.m}"]
    for a, b, custo in conexoes:
        linhas.append(f"{a} {b} {custo}")

    with open(args.saida, "w", encoding="utf-8", newline="\n") as arquivo:
        arquivo.write("\n".join(linhas) + "\n")

    print(f"Gerado {args.saida}: {args.n} municípios, {args.m} conexões")

if __name__ == "__main__":
    main()
def ler_rede(caminho):
    """Lê o arquivo da rede e devolve (n, m, conexoes).
    
    Cada conexão é uma tupla (custo, indice, a, b) em que indice é a posição da conexão no arquivo (0, 1, 2, ...).
    """
    with open(caminho, encoding="utf-8") as arquivo:
        numeros = arquivo.read().split()

    n = int(numeros[0])
    m = int(numeros[1])

    conexoes = []
    for i in range(m):
        base = 2 + 3 * i 
        a = int(numeros[base])
        b = int(numeros[base + 1])
        custo = int(numeros[base + 2])
        conexoes.append((custo, i, a, b))

    return n, m, conexoes

if __name__ == "__main__":
    n, m, conexoes = ler_rede("exemplo.txt")
    print("N =", n, "| M =", m)
    print("Primeiras 3:", conexoes[:3])
    print("Total lido:", len(conexoes))

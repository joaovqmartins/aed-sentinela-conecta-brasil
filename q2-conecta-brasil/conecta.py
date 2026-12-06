from union_find import UnionFind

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

def kruskal(n, conexoes):
    """Escolhe as conexões de menor custo total que ligam todos os municípios.
    
    Devolve (selecionadas, custo_total, custo_todas, uf), em que cada item de selecionadas é (a, b, custo, grupos_restantes)."""

    custo_todas = sum(conexao[0] for conexao in conexoes)

    ordenadas = sorted(conexoes)
    uf = UnionFind(n)
    selecionadas = []
    custo_total = 0 

    for custo, indice, a, b in ordenadas:
        if uf.grupos == 1:
            break
        if a == b:
            continue

        if uf.union(a, b):
            selecionadas.append((a, b, custo, uf.grupos))
            custo_total += custo

    return selecionadas, custo_total, custo_todas, uf

def listar_grupos(n, uf):
    """Devolve a lista de grupos de municípios conectados.
    
    Cada grupo é uma lista de cidades em ordem crescente, e os grupos
    vêm ordenados pela menor cidade de cada um 
    """
    grupos_por_raiz = {}
    for cidade in range(1, n + 1):
        raiz = uf.find(cidade)
        if raiz not in grupos_por_raiz:
            grupos_por_raiz[raiz] = []
        grupos_por_raiz[raiz].append(cidade)

    return list(grupos_por_raiz.values())


if __name__ == "__main__":
    for nome in ["exemplo.txt", "desconexa.txt"]:
        n, m, conexoes = ler_rede(nome)
        selecionadas, custo_total, custo_todas, uf = kruskal(n, conexoes)

        print("Arquivo:", nome)
        print("Conexões escolhidas:", len(selecionadas), "| Custo:", custo_total)

        if uf.grupos == 1:
            print("Situação: VIÁVEL")
        else:
            print("Situação: INVIÁVEL")
            for grupo in listar_grupos(n, uf):
                print("  Grupo:", grupo)
                
        print()

    

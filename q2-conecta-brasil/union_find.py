class UnionFind:
    """Controla grupos de municípios conectados (cidades numeradas de 1 a n)."""

    def __init__(self, n):
        self.pai = list(range(n + 1))
        self.tamanho = [1] * (n + 1)
        self.grupos = n

    def find(self, x):
        """Devolve a raiz (representante) do grupo de x."""
        raiz = x

        while self.pai[raiz] != raiz:
            raiz = self.pai[raiz]

        while self.pai[x] != x:
            proximo = self.pai[x]
            self.pai[x] = raiz
            x = proximo
            
        return raiz

    def union(self, a, b): 
        """Junta os grupos de a e b. Devolve True se juntou, False se já estavam juntos."""
        ra = self.find(a)
        rb = self.find(b)
        if ra == rb:
            return False

        if self.tamanho[ra] < self.tamanho[rb]:
            ra, rb = rb, ra
        self.pai[rb] = ra
        self.tamanho[ra] += self.tamanho[rb]
        self.grupos -= 1
        return True 

    def conectados(self, a, b): 
        """RF10: a e b estão no mesmo grupo?""" 
        return self.find(a) == self.find(b)


if __name__ == "__main__":
    uf = UnionFind(5)
    
    print(uf.union(1, 2))
    print(uf.union(3, 4))
    print(uf.union(2, 4))
    
    print(uf.conectados(1, 3))
    print(uf.conectados(1, 5))

    print(uf.grupos)
    print(uf.union(1, 4))

#print(uf.tamanho)
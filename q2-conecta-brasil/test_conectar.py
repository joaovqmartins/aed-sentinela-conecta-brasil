import itertools
import os
import random
import unittest

from conecta import kruskal, ler_rede, listar_grupos, montar_historico, montar_relatorio
from union_find import UnionFind

PASTA = os.path.dirname(os.path.abspath(__file__))


def caminho(nome):
    """Caminho de um arquivo na pasta dos testes."""
    return os.path.join(PASTA, nome)


def conexoes_de(lista):
    """Converte [(a, b, custo), ...] no formato do ler_rede: (custo, indice, a, b)."""
    return [(custo, i, a, b) for i, (a, b, custo) in enumerate(lista)]


def resolver(n, lista):
    """Roda o Kruskal numa rede escrita à mão e devolve tudo o que interessa."""
    selecionadas, custo_total, custo_todas, uf = kruskal(n, conexoes_de(lista))
    grupos = listar_grupos(n, uf)
    pares = [(a, b) for a, b, custo, restantes in selecionadas]
    return pares, custo_total, custo_todas, grupos


def custo_forca_bruta(n, lista):
    """Menor custo testando TODAS as combinações de n - 1 conexões (só para redes pequenas).

    Devolve None se nenhuma combinação liga todas as cidades.
    """
    if n == 1:
        return 0
    melhor = None
    for combinacao in itertools.combinations(lista, n - 1):
        uf = UnionFind(n)
        if all(uf.union(a, b) for a, b, custo in combinacao):
            total = sum(custo for a, b, custo in combinacao)
            if melhor is None or total < melhor:
                melhor = total
    return melhor


class TestUnionFind(unittest.TestCase):

    def test_comeca_com_cada_cidade_sozinha(self):
        uf = UnionFind(5)
        self.assertEqual(uf.grupos, 5)
        self.assertFalse(uf.conectados(1, 2))

    def test_union_junta_e_detecta_ciclo(self):
        uf = UnionFind(5)
        self.assertTrue(uf.union(1, 2))
        self.assertTrue(uf.union(3, 4))
        self.assertTrue(uf.union(2, 4))
        self.assertTrue(uf.conectados(1, 3))
        self.assertFalse(uf.conectados(1, 5))
        self.assertFalse(uf.union(1, 4))
        self.assertEqual(uf.grupos, 2)

    def test_tamanho_do_grupo_na_raiz(self):
        uf = UnionFind(6)
        for a, b in [(1, 2), (3, 4), (1, 3), (5, 6)]:
            uf.union(a, b)
        self.assertEqual(uf.tamanho[uf.find(1)], 4)
        self.assertEqual(uf.tamanho[uf.find(5)], 2)


class TestRedePequena(unittest.TestCase):

    def test_exemplo_do_enunciado(self):
        n, m, conexoes = ler_rede(caminho("exemplo.txt"))
        selecionadas, custo_total, custo_todas, uf = kruskal(n, conexoes)
        self.assertEqual(custo_total, 33)
        self.assertEqual(custo_todas, 88)
        self.assertEqual(len(selecionadas), 6)
        pares = [(a, b) for a, b, custo, restantes in selecionadas]
        self.assertEqual(pares, [(6, 7), (5, 6), (1, 3), (4, 5), (3, 4), (1, 2)])
        restantes = [r for a, b, custo, r in selecionadas]
        self.assertEqual(restantes, [6, 5, 4, 3, 2, 1])

    def test_relatorio_identico_ao_enunciado(self):
        n, m, conexoes = ler_rede(caminho("exemplo.txt"))
        selecionadas, custo_total, custo_todas, uf = kruskal(n, conexoes)
        relatorio = montar_relatorio(n, m, selecionadas, custo_total, custo_todas,
                                     listar_grupos(n, uf))
        with open(caminho("esperado.txt"), encoding="utf-8") as arquivo:
            esperado = arquivo.read()
        self.assertEqual(relatorio, esperado)

    def test_historico_do_exemplo(self):
        n, m, conexoes = ler_rede(caminho("exemplo.txt"))
        selecionadas, *resto = kruskal(n, conexoes)
        historico = montar_historico(selecionadas)
        self.assertTrue(historico.startswith("Conexão: 6 - 7\nCusto: 3\n"
                                             "Grupos independentes restantes: 6\n\n"))
        self.assertTrue(historico.endswith("Grupos independentes restantes: 1\n"))

    def test_uma_cidade_sem_conexoes(self):
        pares, custo_total, custo_todas, grupos = resolver(1, [])
        self.assertEqual(pares, [])
        self.assertEqual(custo_total, 0)
        self.assertEqual(len(grupos), 1)
        relatorio = montar_relatorio(1, 0, [], 0, 0, grupos)
        self.assertIn("Economia percentual: 0,00%", relatorio)
        self.assertIn("REDE COMPLETAMENTE CONECTADA", relatorio)


class TestRedeDesconectada(unittest.TestCase):

    def test_arquivo_desconexa(self):
        n, m, conexoes = ler_rede(caminho("desconexa.txt"))
        selecionadas, custo_total, custo_todas, uf = kruskal(n, conexoes)
        self.assertEqual(listar_grupos(n, uf), [[1, 2, 3], [4, 5], [6]])
        self.assertEqual(custo_total, 15)

    def test_relatorio_informa_inviavel(self):
        pares, custo_total, custo_todas, grupos = resolver(4, [(1, 2, 5), (3, 4, 7)])
        n_sel = len(pares)
        relatorio = montar_relatorio(4, 2, [(1, 2, 5, 3), (3, 4, 7, 2)],
                                     custo_total, custo_todas, grupos)
        self.assertEqual(n_sel, 2)
        self.assertIn("Situação: REDE INVIÁVEL", relatorio)
        self.assertIn("Grupo 1: 1, 2", relatorio)
        self.assertIn("Grupo 2: 3, 4", relatorio)
        self.assertNotIn("Economia", relatorio)

    def test_cidade_sem_nenhuma_conexao(self):
        pares, custo_total, custo_todas, grupos = resolver(4, [(1, 2, 1), (2, 3, 1)])
        self.assertEqual(grupos, [[1, 2, 3], [4]])


class TestMesmoCusto(unittest.TestCase):

    def test_todas_com_o_mesmo_custo(self):
        pares, custo_total, custo_todas, grupos = resolver(3, [(1, 2, 5), (2, 3, 5), (1, 3, 5)])
        self.assertEqual(custo_total, 10)
        self.assertEqual(len(pares), 2)
        self.assertEqual(pares, [(1, 2), (2, 3)])

    def test_empate_misturado_com_custos_diferentes(self):
        lista = [(1, 2, 4), (2, 3, 4), (3, 4, 4), (1, 4, 4), (1, 3, 1)]
        pares, custo_total, custo_todas, grupos = resolver(4, lista)
        self.assertEqual(custo_total, 9)
        self.assertEqual(pares, [(1, 3), (1, 2), (3, 4)])


class TestCasosEspeciais(unittest.TestCase):

    def test_laco_e_ignorado(self):
        pares, custo_total, custo_todas, grupos = resolver(2, [(1, 1, 1), (1, 2, 10)])
        self.assertEqual(pares, [(1, 2)])
        self.assertEqual(custo_total, 10)

    def test_conexao_duplicada(self):
        lista = [(1, 2, 3), (1, 2, 3), (2, 1, 3), (2, 3, 4)]
        pares, custo_total, custo_todas, grupos = resolver(3, lista)
        self.assertEqual(pares, [(1, 2), (2, 3)])
        self.assertEqual(custo_total, 7)
        self.assertEqual(custo_todas, 13)


class TestProvaReal(unittest.TestCase):

    def test_compara_com_forca_bruta(self):
        sorteio = random.Random(2026)
        for _ in range(300):
            n = sorteio.randint(1, 6)
            m = sorteio.randint(0, 9)
            lista = [(sorteio.randint(1, n), sorteio.randint(1, n), sorteio.randint(1, 5))
                     for _ in range(m)]
            pares, custo_total, custo_todas, grupos = resolver(n, lista)
            esperado = custo_forca_bruta(n, lista)
            if esperado is None:
                self.assertGreater(len(grupos), 1, lista)
            else:
                self.assertEqual(len(grupos), 1, lista)
                self.assertEqual(custo_total, esperado, lista)
                self.assertEqual(len(pares), n - 1, lista)


if __name__ == "__main__":
    unittest.main()
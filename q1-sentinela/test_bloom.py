"""Testes automatizados do Filtro de Bloom (Q1 — Operação Sentinela)."""

import os
import subprocess
import sys
import unittest

from bloom import (FiltroBloom, VetorDeBits, calcular_k, calcular_m,
                   calcular_posicoes, taxa_fp_teorica)

PASTA = os.path.dirname(os.path.abspath(__file__))


def gerar_ids(quantidade, inicio=0):
    """Ids no formato do enunciado: USR-00000000, USR-00000001, ..."""
    return [f"USR-{i:08X}" for i in range(inicio, inicio + quantidade)]


class TestVetorDeBits(unittest.TestCase):

    def test_arredonda_bytes_para_cima(self):
        self.assertEqual(VetorDeBits(8).memoria_bytes(), 1)
        self.assertEqual(VetorDeBits(9).memoria_bytes(), 2)
        self.assertEqual(VetorDeBits(17).memoria_bytes(), 3)

    def test_comeca_zerado(self):
        v = VetorDeBits(64)
        self.assertEqual(v.bits_ligados(), 0)
        self.assertFalse(any(v.testar(i) for i in range(64)))

    def test_ligar_nao_afeta_vizinhos(self):
        v = VetorDeBits(17)
        v.ligar(13)
        self.assertEqual(v.bytes[1], 0b00100000)
        self.assertTrue(v.testar(13))
        self.assertFalse(v.testar(12))
        self.assertFalse(v.testar(14))

    def test_ligar_duas_vezes_conta_uma(self):
        v = VetorDeBits(17)
        v.ligar(5)
        v.ligar(5)
        self.assertEqual(v.bits_ligados(), 1)

    def test_primeiro_e_ultimo_bit(self):
        v = VetorDeBits(17)
        v.ligar(0)
        v.ligar(16)
        self.assertTrue(v.testar(0))
        self.assertTrue(v.testar(16))

    def test_tamanho_invalido(self):
        with self.assertRaises(ValueError):
            VetorDeBits(0)


class TestDimensionamento(unittest.TestCase):

    def test_configuracoes_do_enunciado(self):
        casos = [(0.05, 12_470_449, 4), (0.01, 19_170_117, 7), (0.001, 28_755_176, 10)]
        for p, m_esperado, k_esperado in casos:
            with self.subTest(p=p):
                m = calcular_m(2_000_000, p)
                self.assertEqual(m, m_esperado)
                self.assertEqual(calcular_k(m, 2_000_000), k_esperado)

    def test_taxa_teorica_bate_com_a_desejada(self):
        for p in (0.05, 0.01, 0.001):
            with self.subTest(p=p):
                m = calcular_m(2_000_000, p)
                k = calcular_k(m, 2_000_000)
                self.assertAlmostEqual(taxa_fp_teorica(m, k, 2_000_000), p, delta=p * 0.05)

    def test_k_minimo_e_um(self):
        self.assertEqual(calcular_k(calcular_m(10, 0.6), 10), 1)

    def test_parametros_invalidos(self):
        for n, p in [(0, 0.01), (-5, 0.01), (1000, 0), (1000, 1), (1000, 1.5)]:
            with self.subTest(n=n, p=p):
                with self.assertRaises(ValueError):
                    calcular_m(n, p)


class TestPosicoes(unittest.TestCase):

    def test_valores_conhecidos(self):
        self.assertEqual(calcular_posicoes("USR-8F31A92C", 7, 9586),
                         [5380, 6871, 8362, 267, 1758, 3249, 4740])

    def test_quantidade_e_intervalo(self):
        m = 28_755_176
        for identificador in gerar_ids(1000):
            posicoes = calcular_posicoes(identificador, 10, m)
            self.assertEqual(len(posicoes), 10)
            self.assertTrue(all(0 <= p < m for p in posicoes))

    def test_igual_em_outra_execucao_do_python(self):
        codigo = "from bloom import calcular_posicoes; print(calcular_posicoes('USR-8F31A92C', 7, 9586))"
        saida = subprocess.run([sys.executable, "-c", codigo], capture_output=True,
                               text=True, check=True, cwd=PASTA).stdout.strip()
        self.assertEqual(saida, str(calcular_posicoes("USR-8F31A92C", 7, 9586)))


class TestFiltroBloom(unittest.TestCase):

    def test_filtro_vazio_nao_contem_nada(self):
        f = FiltroBloom(1000, 0.01)
        self.assertFalse(f.contem("USR-8F31A92C"))

    def test_insercao_liga_k_bits(self):
        f = FiltroBloom(1000, 0.01)
        f.adicionar("USR-8F31A92C")
        self.assertTrue(f.contem("USR-8F31A92C"))
        self.assertEqual(f.bits.bits_ligados(), f.k)
        self.assertEqual(f.quantidade, 1)

    def test_nenhum_falso_negativo(self):
        ids = gerar_ids(50_000)
        f = FiltroBloom(len(ids), 0.01)
        for identificador in ids:
            f.adicionar(identificador)
        falsos_negativos = [x for x in ids if not f.contem(x)]
        self.assertEqual(falsos_negativos, [])

    def test_taxa_de_falsos_positivos_proxima_da_desejada(self):
        for p in (0.05, 0.01):
            with self.subTest(p=p):
                f = FiltroBloom(50_000, p)
                for identificador in gerar_ids(50_000):
                    f.adicionar(identificador)
                desconhecidos = gerar_ids(50_000, inicio=0x80000000)
                observada = sum(f.contem(x) for x in desconhecidos) / len(desconhecidos)
                self.assertLess(abs(observada - p), p * 0.3)

    def test_mesmos_dados_mesmos_bits(self):
        a, b = FiltroBloom(1000, 0.01), FiltroBloom(1000, 0.01)
        for identificador in gerar_ids(1000):
            a.adicionar(identificador)
            b.adicionar(identificador)
        self.assertEqual(a.bits.bytes, b.bits.bytes)

    def test_memoria_menor_que_os_ids(self):
        f = FiltroBloom(2_000_000, 0.01)
        self.assertLess(f.memoria_bytes(), 2_000_000 * 12 / 5)


if __name__ == "__main__":
    unittest.main()
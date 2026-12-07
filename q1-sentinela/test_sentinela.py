"""Testes de ponta a ponta do programa principal (Q1 — Operação Sentinela)."""

import os
import subprocess
import sys
import tempfile
import unittest

PASTA = os.path.dirname(os.path.abspath(__file__))

SAIDA_DO_ENUNCIADO = """USR-92AC110F
Classificação: POSSIVELMENTE_CONHECIDO
Verificação definitiva: ENCONTRADO

USR-00000001
Classificação: DEFINITIVAMENTE_DESCONHECIDO
Verificação definitiva: DISPENSADA

USR-8F31A92C
Classificação: POSSIVELMENTE_CONHECIDO
Verificação definitiva: ENCONTRADO
"""


def escrever(caminho, linhas, fim="\n"):
    with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
        arquivo.write(fim.join(linhas) + fim)


def ler(caminho):
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        return arquivo.read()


class TestProgramaPrincipal(unittest.TestCase):

    def setUp(self):
        self._temp = tempfile.TemporaryDirectory()
        self.dir = self._temp.name

    def tearDown(self):
        self._temp.cleanup()

    def caminho(self, nome):
        return os.path.join(self.dir, nome)

    def rodar(self, *argumentos):
        """Roda o sentinela.py como o professor rodaria, com saída e banco na pasta temporária."""
        comando = [sys.executable, os.path.join(PASTA, "sentinela.py"),
                   "--saida", self.caminho("saida.txt"),
                   "--relatorio", self.caminho("relatorio.txt"),
                   "--banco", self.caminho("historico.db"), *argumentos]
        return subprocess.run(comando, capture_output=True, text=True, encoding="utf-8", cwd=PASTA)

    def test_exemplo_do_enunciado(self):
        escrever(self.caminho("h.txt"), ["USR-8F31A92C", "USR-1B7D440E", "USR-92AC110F",
                                         "USR-65E8D200", "USR-0F49B83A"])
        escrever(self.caminho("c.txt"), ["USR-92AC110F", "USR-00000001", "USR-8F31A92C"])
        r = self.rodar("--historico", self.caminho("h.txt"), "--consultas", self.caminho("c.txt"),
                       "--n-esperado", "1000")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(ler(self.caminho("saida.txt")), SAIDA_DO_ENUNCIADO)

    def test_nenhum_historico_e_dispensado(self):
        ids = [f"USR-{i:08X}" for i in range(20_000)]
        escrever(self.caminho("h.txt"), ids)
        r = self.rodar("--historico", self.caminho("h.txt"), "--consultas", self.caminho("h.txt"),
                       "--n-esperado", str(len(ids)), "--taxa-fp", "0.05")
        self.assertEqual(r.returncode, 0, r.stderr)
        saida = ler(self.caminho("saida.txt"))
        self.assertNotIn("DEFINITIVAMENTE_DESCONHECIDO", saida)
        self.assertEqual(saida.count(": ENCONTRADO"), len(ids))
        self.assertNotIn("NÃO_ENCONTRADO", saida)

    def test_taxas_observadas_das_tres_configuracoes(self):
        historico = [f"USR-{i:08X}" for i in range(20_000)]
        desconhecidos = [f"USR-{i:08X}" for i in range(0x80000000, 0x80000000 + 20_000)]
        escrever(self.caminho("h.txt"), historico)
        escrever(self.caminho("c.txt"), desconhecidos)
        for p in (0.05, 0.01, 0.001):
            with self.subTest(p=p):
                r = self.rodar("--historico", self.caminho("h.txt"), "--consultas", self.caminho("c.txt"),
                               "--n-esperado", str(len(historico)), "--taxa-fp", str(p))
                self.assertEqual(r.returncode, 0, r.stderr)
                falsos = ler(self.caminho("saida.txt")).count("NÃO_ENCONTRADO")
                self.assertLess(abs(falsos / len(desconhecidos) - p), max(p * 0.3, 0.0005))

    def test_entrada_suja(self):
        # Windows (\r\n), linhas vazias e espaços nas pontas não podem atrapalhar.
        escrever(self.caminho("h.txt"), ["USR-92AC110F", "", "  USR-8F31A92C  "], fim="\r\n")
        escrever(self.caminho("c.txt"), ["", "USR-8F31A92C ", "USR-92AC110F"], fim="\r\n")
        r = self.rodar("--historico", self.caminho("h.txt"), "--consultas", self.caminho("c.txt"),
                       "--n-esperado", "1000")
        self.assertEqual(r.returncode, 0, r.stderr)
        saida = ler(self.caminho("saida.txt"))
        self.assertEqual(saida.count(": ENCONTRADO"), 2)
        self.assertNotIn("\r", saida)

    def test_consulta_individual(self):
        escrever(self.caminho("h.txt"), ["USR-92AC110F"])
        r = self.rodar("--historico", self.caminho("h.txt"), "--n-esperado", "1000",
                       "--consulta", "USR-92AC110F")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "USR-92AC110F\nClassificação: POSSIVELMENTE_CONHECIDO\n"
                                   "Verificação definitiva: ENCONTRADO\n")

    def test_relatorio_gerado(self):
        escrever(self.caminho("h.txt"), ["USR-92AC110F"])
        escrever(self.caminho("c.txt"), ["USR-92AC110F", "USR-00000001"])
        r = self.rodar("--historico", self.caminho("h.txt"), "--consultas", self.caminho("c.txt"),
                       "--n-esperado", "1000")
        self.assertEqual(r.returncode, 0, r.stderr)
        relatorio = ler(self.caminho("relatorio.txt"))
        self.assertIn("Consultas processadas: 2", relatorio)
        self.assertIn("Taxa observada de alarmes falsos", relatorio)

    def test_parametros_invalidos(self):
        escrever(self.caminho("h.txt"), ["USR-92AC110F"])
        casos = [("--taxa-fp", "0"), ("--taxa-fp", "1"), ("--n-esperado", "0"),
                 ("--historico", self.caminho("nao_existe.txt"))]
        for opcao, valor in casos:
            with self.subTest(opcao=opcao, valor=valor):
                r = self.rodar("--historico", self.caminho("h.txt"), "--consultas", self.caminho("h.txt"),
                               opcao, valor)
                self.assertEqual(r.returncode, 2)
                self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
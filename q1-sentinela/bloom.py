"""Filtro de Bloom implementado à mão para a Operação Sentinela."""

import math

LN2 = math.log(2)


def calcular_m(n_esperado, taxa_fp):
    """Quantidade de bits: m = ceil(-n * ln(p) / (ln 2)^2)."""
    if n_esperado <= 0:
        raise ValueError("n_esperado deve ser maior que zero")
    if not 0 < taxa_fp < 1:
        raise ValueError("taxa_fp deve estar entre 0 e 1 (exclusivo)")
    return math.ceil(-n_esperado * math.log(taxa_fp) / (LN2 ** 2))


def calcular_k(m, n_esperado):
    """Quantidade de funções de hash: k = (m / n) * ln 2, no mínimo 1."""
    return max(1, round((m / n_esperado) * LN2))


def taxa_fp_teorica(m, k, n_inseridos):
    """Taxa de falsos positivos esperada: (1 - e^(-k*n/m))^k."""
    return (1 - math.exp(-k * n_inseridos / m)) ** k


class VetorDeBits:
    """Vetor de m bits guardado num bytearray (8 bits por byte)."""

    def __init__(self, tamanho_em_bits):
        if tamanho_em_bits <= 0:
            raise ValueError("o vetor precisa ter pelo menos 1 bit")
        self.tamanho = tamanho_em_bits

        self.bytes = bytearray((tamanho_em_bits + 7) // 8)

    def ligar(self, posicao):
        self.bytes[posicao // 8] |= 1 << (posicao % 8)

    def testar(self, posicao):
        return (self.bytes[posicao // 8] >> (posicao % 8)) & 1 == 1

    def memoria_bytes(self):
        return len(self.bytes)

    def bits_ligados(self):

        return sum(bin(b).count("1") for b in self.bytes)
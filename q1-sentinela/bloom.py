"""Filtro de Bloom implementado à mão para a Operação Sentinela."""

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
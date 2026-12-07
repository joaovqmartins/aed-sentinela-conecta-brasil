"""Operação Sentinela: classifica identificadores com Filtro de Bloom + SQLite."""

import argparse
import os
import sys
import time

from bloom import FiltroBloom
from repositorio import TAMANHO_LOTE, RepositorioSQLite

POSSIVELMENTE_CONHECIDO = "POSSIVELMENTE_CONHECIDO"
DEFINITIVAMENTE_DESCONHECIDO = "DEFINITIVAMENTE_DESCONHECIDO"
ENCONTRADO = "ENCONTRADO"
NAO_ENCONTRADO = "NÃO_ENCONTRADO"
DISPENSADA = "DISPENSADA"


def ler_ids(caminho):
    """Lê um id por linha, sem carregar o arquivo inteiro na memória."""
    with open(caminho, encoding="utf-8") as arquivo:
        for linha in arquivo:
            identificador = linha.strip()
            if identificador:
                yield identificador


def carregar_historico(caminho, filtro, repositorio):
    """Insere cada id no filtro e no SQLite. Devolve (tempo_filtro, tempo_banco, tamanho_ids)."""
    tempo_filtro = tempo_banco = 0.0
    tamanho_ids = 0 
    lote = []
    for identificador in ler_ids(caminho):
        inicio = time.perf_counter()
        filtro.adicionar(identificador)
        tempo_filtro += time.perf_counter() - inicio

        tamanho_ids += len(identificador.encode("utf-8"))
        lote.append(identificador)
        if len(lote) == TAMANHO_LOTE:
            inicio = time.perf_counter()
            repositorio.inserir_lote(lote)
            tempo_banco += time.perf_counter() - inicio
            lote = []

    inicio = time.perf_counter()
    if lote:
        repositorio.inserir_lote(lote)
    repositorio.confirmar()
    tempo_banco += time.perf_counter() - inicio
    return tempo_filtro, tempo_banco, tamanho_ids

def formatar_bytes(quantidade):
    """2396265 -> '2,29 MB' (potências de 1024)."""
    for unidade in ("bytes", "KB", "MB", "GB"):
        if quantidade < 1024 or unidade == "GB":
            break
        quantidade /= 1024
    if unidade == "bytes":
        return f"{quantidade} bytes"
    return f"{quantidade:.2f} {unidade}".replace(".", ",")


def porcentagem(parte, total):
    """porcentagem(25, 200) -> '12,50%'; não quebra se o total for zero."""
    valor = 100 * parte / total if total else 0.0
    return f"{valor:.2f}%".replace(".", ",")


def segundos(valor):
    return f"{valor:.2f} s".replace(".", ",")


def montar_relatorio(filtro, repositorio, estatisticas, tempos, tamanho_ids):
    """Relatório de execução (RF07 e RF08): configuração, memória, tempos e qualidade."""
    tempo_filtro, tempo_banco, tempo_consultas = tempos
    e = estatisticas
    desconhecidos = e["dispensadas"] + e["falsos_alarmes"]

    linhas = [
        "=== OPERAÇÃO SENTINELA — RELATÓRIO DE EXECUÇÃO ===",
        "",
        "[Configuração]",
        f"Registros esperados (n): {filtro.n_esperado}",
        f"Taxa desejada de falsos alarmes: {porcentagem(filtro.taxa_fp, 1)}",
        f"Tamanho do vetor (m): {filtro.m} bits",
        f"Funções de hash (k): {filtro.k}",
        "",
        "[Memória]",
        f"Filtro de Bloom: {formatar_bytes(filtro.memoria_bytes())}",
        f"Identificadores em texto: {formatar_bytes(tamanho_ids)}",
        f"Banco SQLite em disco: {formatar_bytes(repositorio.tamanho_arquivo_bytes())}",
        f"Bits ligados no filtro: {porcentagem(filtro.bits.bits_ligados(), filtro.m)}",
        "",
        "[Tempos]",
        f"Carga do histórico no filtro: {segundos(tempo_filtro)}",
        f"Carga do histórico no SQLite: {segundos(tempo_banco)}",
        f"Execução das consultas: {segundos(tempo_consultas)}",
        "",
        "[Consultas]",
        f"Registros históricos carregados: {filtro.quantidade}",
        f"Consultas processadas: {e['consultas']}",
        f"Consultas dispensadas: {e['dispensadas']} ({porcentagem(e['dispensadas'], e['consultas'])})",
        f"Verificações definitivas: {e['verificacoes']} ({porcentagem(e['verificacoes'], e['consultas'])})",
        f"Encontrados no histórico: {e['encontrados']}",
        f"Alarmes falsos: {e['falsos_alarmes']}",
        "",
        "[Qualidade]",
        f"Consultas com identificadores desconhecidos: {desconhecidos}",
        f"Taxa observada de alarmes falsos: {porcentagem(e['falsos_alarmes'], desconhecidos)}",
        f"Taxa teórica de alarmes falsos: {porcentagem(filtro.taxa_fp_teorica(), 1)}",
    ]
    return "\n".join(linhas) + "\n"

def classificar(identificador, filtro, repositorio, estatisticas):
    """Devolve (classificação, verificação definitiva) de um id e atualiza os contadores."""
    estatisticas["consultas"] += 1
    if not filtro.contem(identificador):
        estatisticas["dispensadas"] += 1
        return DEFINITIVAMENTE_DESCONHECIDO, DISPENSADA

    estatisticas["verificacoes"] += 1
    if repositorio.existe(identificador):
        estatisticas["encontrados"] += 1
        return POSSIVELMENTE_CONHECIDO, ENCONTRADO

    estatisticas["falsos_alarmes"] += 1
    return POSSIVELMENTE_CONHECIDO, NAO_ENCONTRADO


def formatar_bloco(identificador, classificacao, verificacao):
    return (f"{identificador}\n"
            f"Classificação: {classificacao}\n"
            f"Verificação definitiva: {verificacao}\n")


def processar_consultas(caminho_consultas, caminho_saida, filtro, repositorio, estatisticas):
    """Classifica cada id do arquivo e grava a saída. Devolve o tempo gasto."""
    pasta = os.path.dirname(caminho_saida)
    if pasta:
        os.makedirs(pasta, exist_ok=True)
    inicio = time.perf_counter()
    with open(caminho_saida, "w", encoding="utf-8", newline="\n") as saida:
        primeiro = True
        for identificador in ler_ids(caminho_consultas):
            classificacao, verificacao = classificar(identificador, filtro, repositorio, estatisticas)
            if not primeiro:
                saida.write("\n")
            saida.write(formatar_bloco(identificador, classificacao, verificacao))
            primeiro = False
    return time.perf_counter() - inicio


def criar_parser():
    parser = argparse.ArgumentParser(description="Operação Sentinela: Filtro de Bloom + SQLite.")
    parser.add_argument("--historico", default="dados/historico.txt")
    parser.add_argument("--consultas", default="dados/consultas.txt")
    parser.add_argument("--n-esperado", type=int, default=2_000_000)
    parser.add_argument("--taxa-fp", type=float, default=0.01)
    parser.add_argument("--saida", default="resultados/saida.txt")
    parser.add_argument("--banco", default="dados/historico.db")
    parser.add_argument("--consulta", help="classifica um único id e imprime na tela")
    parser.add_argument("--relatorio", default="resultados/relatorio.txt")
    return parser


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = criar_parser()
    args = parser.parse_args()

    if not os.path.exists(args.historico):
        parser.error(f"arquivo não encontrado: {args.historico}")
    if not args.consulta and not os.path.exists(args.consultas):
        parser.error(f"arquivo não encontrado: {args.consultas}")
    if args.n_esperado <= 0:
        parser.error("--n-esperado deve ser maior que zero")
    if not 0 < args.taxa_fp < 1:
        parser.error("--taxa-fp deve estar entre 0 e 1 (exclusivo)")

    filtro = FiltroBloom(args.n_esperado, args.taxa_fp)
    repositorio = RepositorioSQLite(args.banco)
    estatisticas = {"consultas": 0, "dispensadas": 0, "verificacoes": 0,
                    "encontrados": 0, "falsos_alarmes": 0}

    tempo_filtro, tempo_banco, tamanho_ids = carregar_historico(args.historico, filtro, repositorio)

    if args.consulta:
        identificador = args.consulta.strip()
        classificacao, verificacao = classificar(identificador, filtro, repositorio, estatisticas)
        print(formatar_bloco(identificador, classificacao, verificacao), end="")
    else:
        tempo_consultas = processar_consultas(args.consultas, args.saida, filtro,
                                              repositorio, estatisticas)
        relatorio = montar_relatorio(filtro, repositorio, estatisticas,
                                     (tempo_filtro, tempo_banco, tempo_consultas), tamanho_ids)
        pasta = os.path.dirname(args.relatorio)
        if pasta:
            os.makedirs(pasta, exist_ok=True)
        with open(args.relatorio, "w", encoding="utf-8", newline="\n") as arquivo:
            arquivo.write(relatorio)
        print(relatorio)
        print(f"Saída gravada em {args.saida}")
        print(f"Relatório gravado em {args.relatorio}")

    repositorio.fechar()


if __name__ == "__main__":
    main()

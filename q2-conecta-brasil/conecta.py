import argparse
import sys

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

def formatar_percentual(valor):
    """Formata 62.5 como '62,50' (duas casas, vírgula decimal)."""
    return f"{valor:.2f}".replace(".", ",")

def montar_relatorio(n, m, selecionadas, custo_total, custo_todas, grupos):
    """Monta o texto do relatório principal no formato do enunciado."""
    linhas = []
    linhas.append("=== CONECTA BRASIL ===")
    linhas.append("")
    linhas.append(f"Municípios analisados: {n}")
    linhas.append(f"Conexões disponíveis: {m}")
    linhas.append("")
    linhas.append("Conexões selecionadas:")
    linhas.append("")
    for a, b, custo, restantes in selecionadas:
        linhas.append(f"{a} - {b} | Custo: {custo}")
    linhas.append("")
    linhas.append("-" * 28)
    linhas.append("")
    linhas.append(f"Total de conexões: {len(selecionadas)}")
    linhas.append(f"Custo total: {custo_total}")
    linhas.append("")

    if len(grupos) == 1:
        economia = custo_todas - custo_total
        if custo_todas > 0:
            percentual = economia / custo_todas * 100
        else:
            percentual = 0
        linhas.append(f"Custo de todas as conexões: {custo_todas}")
        linhas.append(f"Economia obtida: {economia}")
        linhas.append(f"Economia percentual: {formatar_percentual(percentual)}%")
        linhas.append("")
        linhas.append("Situação: REDE COMPLETAMENTE CONECTADA")
    else:
        linhas.append("Situação: REDE INVIÁVEL")
        linhas.append("")
        linhas.append(f"Grupos isolados: {len(grupos)}")
        for numero, grupo in enumerate(grupos, start=1):
            cidades = ", ".join(str(cidade) for cidade in grupo)
            linhas.append(f"Grupo {numero}: {cidades}")

    return "\n".join(linhas) + "\n"

def montar_historico(selecionadas):
    """Monta o texto do historico.txt: um bloco por conexão selecionada."""
    blocos = []
    for a, b, custo, restantes in selecionadas:
        bloco = (
            f"Conexão: {a} - {b}\n"
            f"Custo: {custo}\n"
            f"Grupos independentes restantes: {restantes}"
        )
        blocos.append(bloco)
    return "\n\n".join(blocos) + "\n"

def gravar(caminho, texto):
    """Grava o texto num arquivo em UTF-8."""
    with open(caminho, "w", encoding="utf-8", newline="\n") as arquivo: 
        arquivo.write(texto)

def criar_parser():
    """Define os argumentos aceitos na linha de comando."""
    parser = argparse.ArgumentParser(
        description="Conecta Brasil: seleciona as conexões de menor custo (kruskal)."
    )
    parser.add_argument("rede", help="arquivo de entrada no formato 'N M' + M linhas 'A B C'")
    parser.add_argument("--saida", default="saida.txt",
                        help="arquivo do relatório (padrão: saida.txt)")
    parser.add_argument("--historico", default="historico.txt",
                        help="arquivo do histórico (padrão: historico.txt)")
    parser.add_argument("--consulta", nargs=2, type=int, action="append",
                        metavar=("A", "B"),
                        help="verifica se A e B estão conectados (pode repetir)")
    return parser
        

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = criar_parser()
    args = parser.parse_args()

    n, m, conexoes = ler_rede(args.rede)
    selecionadas, custo_total, custo_todas, uf = kruskal(n, conexoes)

    grupos = listar_grupos(n, uf)

    relatorio = montar_relatorio(n, m, selecionadas, custo_total, custo_todas, grupos)
    print(relatorio, end="")
    gravar(args.saida, relatorio)
    gravar(args.historico, montar_historico(selecionadas))

    if args.consulta: 
        print()
        for a, b in args.consulta:
            if not (1 <= a <= n and 1 <= b <= n):
                parser.error(f"município fora do intervalo 1..{n}: {a} - {b}")
            if uf.conectados(a, b):
                situacao = "CONECTADOS"
            else:
                situacao = "NÃO CONECTADOS"
            print(f"Consulta: {a} - {b} | {situacao}")

if __name__ == "__main__":
    main()


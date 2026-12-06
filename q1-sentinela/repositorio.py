"""Verificação definitiva da Operação Sentinela: histórico em uma tabela SQLite indexada."""

import os
import sqlite3

TAMANHO_LOTE = 50_000


class RepositorioSQLite:
    """Guarda os ids históricos em disco e responde se um id existe de verdade."""

    def __init__(self, caminho):
        self.caminho = caminho
        pasta = os.path.dirname(caminho)
        if pasta:
            os.makedirs(pasta, exist_ok=True)
        if os.path.exists(caminho):
            os.remove(caminho)

        self.conexao = sqlite3.connect(caminho)
        self.conexao.execute("PRAGMA journal_mode = OFF")    
        self.conexao.execute("PRAGMA synchronous = OFF")     
        self.conexao.execute("PRAGMA cache_size = -65536")   
        self.conexao.execute("CREATE TABLE historico (id TEXT PRIMARY KEY) WITHOUT ROWID") 
        self.consultas = 0

    def inserir_lote(self, ids):
        self.conexao.executemany(
            "INSERT OR IGNORE INTO historico (id) VALUES (?)",
            ((identificador,) for identificador in ids),
        )

    def confirmar(self):
        self.conexao.commit()

    def existe(self, identificador):
        self.consultas += 1
        cursor = self.conexao.execute("SELECT 1 FROM historico WHERE id = ?", (identificador,))
        return cursor.fetchone() is not None

    def quantidade(self):
        return self.conexao.execute("SELECT COUNT(*) FROM historico").fetchone()[0]

    def tamanho_arquivo_bytes(self):
        return os.path.getsize(self.caminho)

    def fechar(self):
        self.conexao.close()
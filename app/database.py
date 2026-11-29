"""Camada de acesso ao banco SQLite da Rede Solidária."""
from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS familias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_responsavel TEXT NOT NULL,
    bairro TEXT NOT NULL DEFAULT '',
    telefone TEXT NOT NULL DEFAULT '',
    num_pessoas INTEGER NOT NULL DEFAULT 1,
    criancas INTEGER NOT NULL DEFAULT 0,
    ultimo_atendimento TEXT,
    criado_em TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS doacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item TEXT NOT NULL,
    categoria TEXT NOT NULL DEFAULT 'alimento',
    quantidade INTEGER NOT NULL CHECK (quantidade > 0),
    doador TEXT NOT NULL DEFAULT '',
    criado_em TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS atendimentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    familia_id INTEGER NOT NULL REFERENCES familias(id),
    doacao_id INTEGER NOT NULL REFERENCES doacoes(id),
    quantidade INTEGER NOT NULL CHECK (quantidade > 0),
    voluntario TEXT NOT NULL DEFAULT '',
    criado_em TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS voluntarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    funcao TEXT NOT NULL DEFAULT 'apoio'
);

CREATE INDEX IF NOT EXISTS idx_atendimentos_familia ON atendimentos(familia_id);
CREATE INDEX IF NOT EXISTS idx_atendimentos_doacao ON atendimentos(doacao_id);
"""


class Database:
    """Conexão simples com o SQLite, uma conexão por operação."""

    def __init__(self, path: str | Path = "rede_solidaria.db") -> None:
        self.path = str(path)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def init(self) -> None:
        with self.connect() as conn:
            conn.executescript(SCHEMA)

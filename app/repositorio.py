"""Consultas e comandos persistidos no banco."""
from __future__ import annotations

import sqlite3
from datetime import date, datetime, timedelta
from typing import Iterable

from . import regras

CATEGORIAS = ("alimento", "roupa", "higiene", "outro")


def _familia_com_prioridade(row: sqlite3.Row, hoje: date | None = None) -> dict:
    dias = regras.dias_desde(row["ultimo_atendimento"], hoje)
    dados = dict(row)
    dados["dias_sem_atendimento"] = dias
    dados["prioridade"] = regras.calcular_prioridade(
        row["num_pessoas"], row["criancas"], dias
    )
    return dados


def listar_familias(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute(
        "SELECT * FROM familias ORDER BY num_pessoas DESC, nome_responsavel"
    ).fetchall()
    familias = [_familia_com_prioridade(r) for r in rows]
    return sorted(familias, key=lambda f: (-f["prioridade"], f["nome_responsavel"]))


def criar_familia(
    conn: sqlite3.Connection,
    nome_responsavel: str,
    bairro: str,
    telefone: str,
    num_pessoas: int,
    criancas: int,
) -> int:
    if not nome_responsavel.strip():
        raise regras.RegraDeNegocioError("O nome do responsável é obrigatório.")
    if num_pessoas < 1:
        raise regras.RegraDeNegocioError("A família deve ter pelo menos 1 pessoa.")
    if criancas < 0 or criancas > num_pessoas:
        raise regras.RegraDeNegocioError("Número de crianças inválido para a família.")

    with conn:
        cursor = conn.execute(
            """
            INSERT INTO familias (nome_responsavel, bairro, telefone, num_pessoas, criancas)
            VALUES (?, ?, ?, ?, ?)
            """,
            (nome_responsavel.strip(), bairro.strip(), telefone.strip(), num_pessoas, criancas),
        )
    return int(cursor.lastrowid)


def listar_doacoes(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute(
        """
        SELECT d.*,
               COALESCE(SUM(a.quantidade), 0) AS distribuido
        FROM doacoes d
        LEFT JOIN atendimentos a ON a.doacao_id = d.id
        GROUP BY d.id
        ORDER BY d.criado_em DESC, d.id DESC
        """
    ).fetchall()
    doacoes = []
    for row in rows:
        dados = dict(row)
        dados["estoque"] = regras.estoque_disponivel(row["quantidade"], row["distribuido"])
        doacoes.append(dados)
    return doacoes


def criar_doacao(
    conn: sqlite3.Connection,
    item: str,
    categoria: str,
    quantidade: int,
    doador: str,
) -> int:
    if not item.strip():
        raise regras.RegraDeNegocioError("O item doado é obrigatório.")
    if categoria not in CATEGORIAS:
        raise regras.RegraDeNegocioError("Categoria de doação inválida.")
    if quantidade <= 0:
        raise regras.RegraDeNegocioError("A quantidade doada deve ser maior que zero.")

    with conn:
        cursor = conn.execute(
            "INSERT INTO doacoes (item, categoria, quantidade, doador) VALUES (?, ?, ?, ?)",
            (item.strip(), categoria, quantidade, doador.strip()),
        )
    return int(cursor.lastrowid)


def listar_atendimentos(conn: sqlite3.Connection, limite: int = 50) -> list[dict]:
    rows = conn.execute(
        """
        SELECT a.*, f.nome_responsavel, d.item
        FROM atendimentos a
        JOIN familias f ON f.id = a.familia_id
        JOIN doacoes d ON d.id = a.doacao_id
        ORDER BY a.criado_em DESC, a.id DESC
        LIMIT ?
        """,
        (limite,),
    ).fetchall()
    return [dict(r) for r in rows]


def criar_atendimento(
    conn: sqlite3.Connection,
    familia_id: int,
    doacao_id: int,
    quantidade: int,
    voluntario: str,
) -> int:
    familia = conn.execute("SELECT id FROM familias WHERE id = ?", (familia_id,)).fetchone()
    if familia is None:
        raise regras.RegraDeNegocioError("Família não encontrada.")

    doacao = conn.execute("SELECT * FROM doacoes WHERE id = ?", (doacao_id,)).fetchone()
    if doacao is None:
        raise regras.RegraDeNegocioError("Doação não encontrada.")

    distribuido = conn.execute(
        "SELECT COALESCE(SUM(quantidade), 0) AS total FROM atendimentos WHERE doacao_id = ?",
        (doacao_id,),
    ).fetchone()["total"]
    regras.validar_retirada(regras.estoque_disponivel(doacao["quantidade"], distribuido), quantidade)

    agora = datetime.now().isoformat(timespec="seconds")
    with conn:
        cursor = conn.execute(
            """
            INSERT INTO atendimentos (familia_id, doacao_id, quantidade, voluntario, criado_em)
            VALUES (?, ?, ?, ?, ?)
            """,
            (familia_id, doacao_id, quantidade, voluntario.strip(), agora),
        )
        conn.execute(
            "UPDATE familias SET ultimo_atendimento = ? WHERE id = ?",
            (agora, familia_id),
        )
    return int(cursor.lastrowid)


def indicadores(conn: sqlite3.Connection) -> dict:
    familias = listar_familias(conn)
    doacoes = listar_doacoes(conn)
    limite = (date.today() - timedelta(days=30)).isoformat()
    atendimentos_recentes = conn.execute(
        "SELECT COUNT(*) AS total FROM atendimentos WHERE criado_em >= ?",
        (limite,),
    ).fetchone()["total"]

    return {
        "familias_cadastradas": len(familias),
        "familias_prioritarias": sum(1 for f in familias if f["prioridade"] >= 3),
        "taxa_registros_completos": regras.taxa_registros_completos(familias),
        "itens_em_estoque_critico": sum(1 for d in doacoes if d["estoque"] < 5),
        "atendimentos_ultimos_30_dias": atendimentos_recentes,
    }


def resumo_por_categoria(conn: sqlite3.Connection) -> Iterable[dict]:
    rows = conn.execute(
        """
        SELECT d.categoria,
               SUM(d.quantidade) AS doado,
               COALESCE(SUM(a.quantidade), 0) AS distribuido
        FROM doacoes d
        LEFT JOIN atendimentos a ON a.doacao_id = d.id
        GROUP BY d.categoria
        ORDER BY d.categoria
        """
    ).fetchall()
    return [
        {"categoria": r["categoria"], "doado": r["doado"], "distribuido": r["distribuido"]}
        for r in rows
    ]

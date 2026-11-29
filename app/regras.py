"""Regras de negócio da associação: prioridade, estoque e indicadores."""
from __future__ import annotations

from datetime import date, datetime
from typing import Any

PRIORIDADE_MAXIMA = 5


class RegraDeNegocioError(ValueError):
    """Erro esperado quando uma regra de negócio é violada."""


def calcular_prioridade(num_pessoas: int, criancas: int, dias_sem_atendimento: int) -> int:
    """Calcula a prioridade de atendimento de uma família (0 a 5).

    A pontuação soma criticidade de composição familiar e tempo sem atendimento.
    """
    score = 0
    if num_pessoas >= 5:
        score += 2
    elif num_pessoas >= 3:
        score += 1
    if criancas > 0:
        score += 2
    if dias_sem_atendimento >= 30:
        score += 2
    elif dias_sem_atendimento >= 15:
        score += 1
    return min(score, PRIORIDADE_MAXIMA)


def dias_desde(ultimo_atendimento: str | None, hoje: date | None = None) -> int:
    """Quantidade de dias desde o último atendimento (999 se nunca atendida)."""
    if not ultimo_atendimento:
        return 999
    hoje = hoje or date.today()
    referencia = datetime.fromisoformat(ultimo_atendimento).date()
    return max((hoje - referencia).days, 0)


def estoque_disponivel(quantidade_doada: int, quantidade_distribuida: int) -> int:
    """Saldo em estoque de um item doado."""
    return quantidade_doada - quantidade_distribuida


def validar_retirada(estoque: int, quantidade: int) -> None:
    """Impede retiradas acima do saldo disponível."""
    if quantidade <= 0:
        raise RegraDeNegocioError("A quantidade retirada deve ser maior que zero.")
    if quantidade > estoque:
        raise RegraDeNegocioError(
            f"Estoque insuficiente: disponível {estoque}, solicitado {quantidade}."
        )


def taxa_registros_completos(familias: list[Any]) -> float:
    """Percentual de famílias com bairro e telefone preenchidos."""
    if not familias:
        return 0.0
    completas = sum(1 for f in familias if f["bairro"].strip() and f["telefone"].strip())
    return round(completas / len(familias), 2)

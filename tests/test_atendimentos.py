import pytest

from app import repositorio, regras


def _preparar(conn):
    familia_id = repositorio.criar_familia(conn, "Maria", "Centro", "11 90000-0000", 4, 2)
    doacao_id = repositorio.criar_doacao(conn, "Cesta básica", "alimento", 5, "Doador")
    return familia_id, doacao_id


def test_atendimento_baixa_estoque_e_atualiza_familia(conn):
    familia_id, doacao_id = _preparar(conn)

    repositorio.criar_atendimento(conn, familia_id, doacao_id, 2, "Voluntário João")

    atendimentos = repositorio.listar_atendimentos(conn)
    familia = repositorio.listar_familias(conn)[0]

    assert len(atendimentos) == 1
    assert atendimentos[0]["nome_responsavel"] == "Maria"
    assert familia["dias_sem_atendimento"] == 0


def test_impede_atendimento_acima_do_estoque(conn):
    familia_id, doacao_id = _preparar(conn)

    with pytest.raises(regras.RegraDeNegocioError, match="Estoque insuficiente"):
        repositorio.criar_atendimento(conn, familia_id, doacao_id, 9, "Voluntário")

    assert repositorio.listar_atendimentos(conn) == []


def test_impede_atendimento_para_familia_inexistente(conn):
    _, doacao_id = _preparar(conn)

    with pytest.raises(regras.RegraDeNegocioError, match="Família não encontrada"):
        repositorio.criar_atendimento(conn, 999, doacao_id, 1, "Voluntário")


def test_impede_atendimento_de_doacao_inexistente(conn):
    familia_id, _ = _preparar(conn)

    with pytest.raises(regras.RegraDeNegocioError, match="Doação não encontrada"):
        repositorio.criar_atendimento(conn, familia_id, 999, 1, "Voluntário")


def test_soma_de_retiradas_respeita_estoque(conn):
    familia_id, doacao_id = _preparar(conn)

    repositorio.criar_atendimento(conn, familia_id, doacao_id, 3, "Voluntário")
    repositorio.criar_atendimento(conn, familia_id, doacao_id, 2, "Voluntário")

    with pytest.raises(regras.RegraDeNegocioError, match="Estoque insuficiente"):
        repositorio.criar_atendimento(conn, familia_id, doacao_id, 1, "Voluntário")

    assert repositorio.listar_doacoes(conn)[0]["estoque"] == 0


def test_pagina_de_atendimentos_registra_entrega(client):
    client.post(
        "/familias",
        data={
            "nome_responsavel": "Maria",
            "bairro": "Centro",
            "telefone": "11 90000-0000",
            "num_pessoas": "4",
            "criancas": "2",
        },
        follow_redirects=True,
    )
    client.post(
        "/doacoes",
        data={"item": "Cesta básica", "categoria": "alimento", "quantidade": "6", "doador": "Mercado"},
        follow_redirects=True,
    )

    resposta = client.post(
        "/atendimentos",
        data={"familia_id": "1", "doacao_id": "1", "quantidade": "2", "voluntario": "Ana Paula"},
        follow_redirects=True,
    )

    assert resposta.status_code == 200
    assert "Ana Paula" in resposta.text
    assert "Cesta básica" in resposta.text

import pytest

from app import repositorio, regras


def test_registra_doacao_com_estoque_inicial(conn):
    repositorio.criar_doacao(conn, "Arroz 5kg", "alimento", 10, "Mercado do bairro")

    doacoes = repositorio.listar_doacoes(conn)

    assert len(doacoes) == 1
    assert doacoes[0]["estoque"] == 10
    assert doacoes[0]["distribuido"] == 0


def test_estoque_cai_apos_atendimento(conn):
    familia_id = repositorio.criar_familia(conn, "Maria", "Centro", "", 3, 1)
    doacao_id = repositorio.criar_doacao(conn, "Leite", "alimento", 8, "Doador")

    repositorio.criar_atendimento(conn, familia_id, doacao_id, 3, "Voluntário João")

    assert repositorio.listar_doacoes(conn)[0]["estoque"] == 5


@pytest.mark.parametrize(
    "item, categoria, quantidade",
    [
        ("", "alimento", 1),
        ("Arroz", "brinquedo", 1),
        ("Arroz", "alimento", 0),
    ],
)
def test_rejeita_doacao_invalida(conn, item, categoria, quantidade):
    with pytest.raises(regras.RegraDeNegocioError):
        repositorio.criar_doacao(conn, item, categoria, quantidade, "Doador")


def test_pagina_de_doacoes_lista_itens(client):
    client.post(
        "/doacoes",
        data={"item": "Feijão", "categoria": "alimento", "quantidade": "12", "doador": "Ana"},
        follow_redirects=True,
    )

    resposta = client.get("/doacoes")

    assert resposta.status_code == 200
    assert "Feijão" in resposta.text

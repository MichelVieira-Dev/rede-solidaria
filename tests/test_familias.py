import pytest

from app import repositorio, regras


def test_cadastra_e_lista_familia(conn):
    familia_id = repositorio.criar_familia(conn, "Maria Souza", "Jardim Aurora", "11 90000-0000", 4, 2)
    familias = repositorio.listar_familias(conn)

    assert familia_id > 0
    assert len(familias) == 1
    assert familias[0]["nome_responsavel"] == "Maria Souza"
    assert familias[0]["prioridade"] >= 3


def test_ordena_familias_por_prioridade(conn):
    repositorio.criar_familia(conn, "Família Pequena", "Centro", "11 90000-0001", 1, 0)
    repositorio.criar_familia(conn, "Família Grande", "Centro", "11 90000-0002", 6, 3)

    familias = repositorio.listar_familias(conn)

    assert familias[0]["nome_responsavel"] == "Família Grande"
    assert familias[0]["prioridade"] > familias[1]["prioridade"]


@pytest.mark.parametrize(
    "nome, pessoas, criancas",
    [
        ("  ", 2, 0),
        ("Vazia", 0, 0),
        ("Crianças demais", 2, 5),
    ],
)
def test_rejeita_cadastro_invalido(conn, nome, pessoas, criancas):
    with pytest.raises(regras.RegraDeNegocioError):
        repositorio.criar_familia(conn, nome, "Centro", "", pessoas, criancas)


def test_pagina_de_familias_exibe_cadastro(client):
    client.post(
        "/familias",
        data={
            "nome_responsavel": "Ana Lima",
            "bairro": "Vila Nova",
            "telefone": "11 97777-0000",
            "num_pessoas": "3",
            "criancas": "1",
        },
        follow_redirects=True,
    )

    resposta = client.get("/familias")

    assert resposta.status_code == 200
    assert "Ana Lima" in resposta.text
    assert "prioridade" in resposta.text

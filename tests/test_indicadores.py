from app import repositorio


def test_indicadores_de_base_vazia(conn):
    dados = repositorio.indicadores(conn)

    assert dados["familias_cadastradas"] == 0
    assert dados["familias_prioritarias"] == 0
    assert dados["taxa_registros_completos"] == 0.0
    assert dados["itens_em_estoque_critico"] == 0
    assert dados["atendimentos_ultimos_30_dias"] == 0


def test_indicadores_apos_movimentacoes(conn):
    prioritaria = repositorio.criar_familia(conn, "Maria", "Centro", "11 90000-0000", 6, 3)
    repositorio.criar_familia(conn, "João", "", "", 1, 0)
    doacao_id = repositorio.criar_doacao(conn, "Leite", "alimento", 12, "Mercado")
    repositorio.criar_doacao(conn, "Sabonete", "higiene", 2, "Farmácia")
    repositorio.criar_atendimento(conn, prioritaria, doacao_id, 2, "Voluntária Ana")

    dados = repositorio.indicadores(conn)

    assert dados["familias_cadastradas"] == 2
    assert dados["familias_prioritarias"] == 1
    assert dados["taxa_registros_completos"] == 0.5
    assert dados["itens_em_estoque_critico"] == 1
    assert dados["atendimentos_ultimos_30_dias"] == 1


def test_api_de_indicadores_responde_json(client):
    resposta = client.get("/api/indicadores")

    assert resposta.status_code == 200
    assert resposta.json()["familias_cadastradas"] == 0


def test_pagina_de_indicadores(client):
    resposta = client.get("/dashboard")

    assert resposta.status_code == 200
    assert "Indicadores de resultado" in resposta.text


def test_health_check(client):
    assert client.get("/health").json() == {"status": "ok"}

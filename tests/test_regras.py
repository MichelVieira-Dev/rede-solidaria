from datetime import date, timedelta

from app import regras


def test_familia_nunca_atendida_recebe_prioridade_maxima_por_tempo():
    assert regras.dias_desde(None) == 999
    assert regras.calcular_prioridade(2, 0, 999) == 2


def test_familia_grande_com_criancas_e_tempo_sem_atendimento():
    assert regras.calcular_prioridade(5, 2, 40) == 5


def test_prioridade_e_limitada_ao_teto():
    assert regras.calcular_prioridade(10, 10, 400) == regras.PRIORIDADE_MAXIMA


def test_familia_pequena_atendida_recentemente_tem_prioridade_baixa():
    assert regras.calcular_prioridade(1, 0, 2) == 0


def test_prioridade_intermediaria_com_tres_pessoas():
    assert regras.calcular_prioridade(3, 0, 0) == 1


def test_dias_desde_considera_data_de_referencia():
    referencia = date(2026, 11, 1).isoformat()
    assert regras.dias_desde(referencia, date(2026, 11, 11)) == 10


def test_dias_desde_nunca_e_negativo():
    futuro = (date.today() + timedelta(days=5)).isoformat()
    assert regras.dias_desde(futuro) == 0


def test_estoque_disponivel_desconta_distribuicao():
    assert regras.estoque_disponivel(10, 4) == 6


def test_validar_retirada_bloqueia_quantidade_acima_do_estoque():
    try:
        regras.validar_retirada(2, 5)
    except regras.RegraDeNegocioError as erro:
        assert "Estoque insuficiente" in str(erro)
    else:
        raise AssertionError("A retirada acima do estoque deveria falhar")


def test_validar_retirada_exige_quantidade_positiva():
    try:
        regras.validar_retirada(10, 0)
    except regras.RegraDeNegocioError as erro:
        assert "maior que zero" in str(erro)
    else:
        raise AssertionError("Quantidade zero deveria falhar")


def test_taxa_de_registros_completos():
    familias = [
        {"bairro": "Centro", "telefone": "11 99999-0000"},
        {"bairro": "", "telefone": "11 98888-0000"},
    ]
    assert regras.taxa_registros_completos(familias) == 0.5
    assert regras.taxa_registros_completos([]) == 0.0

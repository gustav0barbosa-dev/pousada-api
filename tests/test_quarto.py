import pytest

from app.controllers.quarto_controller import QuartoController
from app.models.excecoes import (
    DadoInvalido,
    NumeroQuartoDuplicado,
    QuartoComReservas,
    QuartoNaoEncontrado,
)
from app.models.quarto import Luxo, Quarto, Standard, Suite, criar_quarto


def test_quarto_e_uma_classe_abstrata():
    with pytest.raises(TypeError):
        Quarto(1, 101)


def test_tres_filhas_herdam_de_quarto():
    for classe in (Standard, Luxo, Suite):
        assert issubclass(classe, Quarto)

    assert Standard(1, 101).numero == 101
    assert Luxo(2, 102).numero == 102
    assert Suite(3, 103).numero == 103


def test_cada_tipo_tem_capacidade_e_diaria_proprias():
    assert (Standard.CAPACIDADE_MAXIMA, Standard.VALOR_DIARIA) == (2, 180.0)
    assert (Luxo.CAPACIDADE_MAXIMA, Luxo.VALOR_DIARIA) == (3, 320.0)
    assert (Suite.CAPACIDADE_MAXIMA, Suite.VALOR_DIARIA) == (4, 550.0)


def test_calculo_e_polimorfico():
    assert Standard(1, 101).calcular_hospedagem(3) == 540.0
    assert Luxo(2, 102).calcular_hospedagem(3) == 960.0
    assert Suite(3, 103).calcular_hospedagem(3) == 1815.0


def test_suite_cobra_taxa_de_servico():
    suite = Suite(1, 301)

    assert suite.calcular_hospedagem(2) == 1210.0
    assert 'taxa de serviço' in suite.descricao


@pytest.mark.parametrize('capacidade, limite', [(Standard, 2), (Luxo, 3), (Suite, 4)])
def test_capacidade_maxima_por_tipo(capacidade, limite):
    quarto = capacidade(1, 101)

    quarto.validar_capacidade(limite)
    with pytest.raises(DadoInvalido):
        quarto.validar_capacidade(limite + 1)


@pytest.mark.parametrize('numero', [0, -1, '101', True])
def test_numero_do_quarto_invalido(numero):
    with pytest.raises(DadoInvalido):
        Standard(1, numero)


def test_fabrica_recusa_tipo_desconhecido():
    with pytest.raises(DadoInvalido):
        criar_quarto(1, 101, 'presidencial')


def test_controller_persiste_e_filtra_por_tipo(quarto_controller, repositorios):
    standard = quarto_controller.criar(101, 'standard')
    suite = quarto_controller.criar(301, 'suite')

    assert standard['id'] == 1
    assert standard['capacidade'] == 2
    assert suite['id'] == 2
    assert suite['valor_diaria'] == 550.0
    assert quarto_controller.listar('standard') == [standard]
    assert quarto_controller.listar('SUITE') == [suite]
    assert quarto_controller.listar('luxo') == []

    outro_controller = QuartoController(
        repositorios['quartos'],
        repositorios['reservas'],
    )
    assert outro_controller.buscar(1) == standard


def test_controller_recusa_numero_repetido(quarto_controller):
    quarto_controller.criar(101, 'standard')

    with pytest.raises(NumeroQuartoDuplicado):
        quarto_controller.criar(101, 'luxo')


def test_controller_devolve_404_para_quarto_inexistente(quarto_controller):
    with pytest.raises(QuartoNaoEncontrado):
        quarto_controller.buscar(99)


def test_controller_atualiza_quarto(quarto_controller):
    criado = quarto_controller.criar(101, 'standard')

    atualizado = quarto_controller.atualizar(criado['id'], 202, 'luxo')

    assert atualizado['id'] == criado['id']
    assert atualizado['numero'] == 202
    assert atualizado['tipo'] == 'luxo'
    assert atualizado['capacidade'] == 3


def test_controller_remove_quarto_sem_reservas(quarto_controller):
    criado = quarto_controller.criar(101, 'standard')

    quarto_controller.remover(criado['id'])

    with pytest.raises(QuartoNaoEncontrado):
        quarto_controller.buscar(criado['id'])


def test_controller_nao_altera_tipo_de_quarto_com_reserva(
        quarto_controller, repositorios):
    criado = quarto_controller.criar(101, 'standard')
    repositorios['reservas'].salvar({
        'quarto_id': criado['id'],
        'hospede_id': 1,
        'checkin': '2027-01-10',
        'checkout': '2027-01-12',
        'quantidade_hospedes': 2,
    })

    atualizado = quarto_controller.atualizar(criado['id'], 102, 'standard')
    assert atualizado['numero'] == 102

    with pytest.raises(QuartoComReservas):
        quarto_controller.atualizar(criado['id'], 102, 'suite')

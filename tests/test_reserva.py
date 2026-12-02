from datetime import date

import pytest

from app.controllers.reserva_controller import ReservaController
from app.models.excecoes import (
    DadoInvalido,
    QuartoComReservas,
    QuartoNaoEncontrado,
    ReservaNaoEncontrada,
    ReservaSobreposta,
)
from app.models.hospede import Hospede
from app.models.quarto import Luxo, Standard, Suite
from app.models.reserva import Reserva


def criar_hospede():
    return Hospede(1, 'Maria Silva', '123.456.789-01', '(11) 99999-9999')


def criar_reserva(quarto=None, checkin=None, checkout=None, quantidade=2,
                  hospede=None):
    quarto = quarto or Standard(1, 101)
    hospede = hospede or criar_hospede()
    return Reserva(
        1,
        quarto,
        hospede,
        checkin or date(2027, 1, 10),
        checkout or date(2027, 1, 13),
        quantidade,
    )


def test_reserva_compõe_quarto_e_hospede():
    quarto = Suite(3, 301)
    hospede = criar_hospede()

    reserva = criar_reserva(quarto=quarto, quantidade=4, hospede=hospede)

    assert reserva.quarto is quarto
    assert reserva.hospede is hospede
    assert reserva.valor_total() == quarto.calcular_hospedagem(3)


def test_checkout_precisa_ser_posterior_ao_checkin():
    with pytest.raises(DadoInvalido):
        criar_reserva(checkin=date(2027, 1, 10), checkout=date(2027, 1, 10))

    with pytest.raises(DadoInvalido):
        criar_reserva(checkin=date(2027, 1, 10), checkout=date(2027, 1, 9))


def test_reserva_respeita_capacidade_do_quarto():
    with pytest.raises(DadoInvalido):
        criar_reserva(quarto=Standard(1, 101), quantidade=3)

    with pytest.raises(DadoInvalido):
        criar_reserva(quarto=Luxo(2, 201), quantidade=4)

    reserva = criar_reserva(quarto=Suite(3, 301), quantidade=4)
    assert reserva.quantidade_hospedes == 4


def test_valor_total_e_polimorfico():
    standard = criar_reserva(quarto=Standard(1, 101))
    suite = criar_reserva(quarto=Suite(3, 301), quantidade=4)

    assert standard.valor_total() == 540.0
    assert suite.valor_total() == 1815.0


def test_reservas_do_mesmo_quarto_nao_se_sobrepoem():
    quarto = Standard(1, 101)
    primeira = criar_reserva(
        quarto=quarto,
        checkin=date(2027, 1, 10),
        checkout=date(2027, 1, 15),
    )
    sobreposta = criar_reserva(
        quarto=quarto,
        checkin=date(2027, 1, 14),
        checkout=date(2027, 1, 18),
    )
    encostada = criar_reserva(
        quarto=quarto,
        checkin=date(2027, 1, 15),
        checkout=date(2027, 1, 17),
    )
    outro_quarto = criar_reserva(
        quarto=Standard(2, 102),
        checkin=date(2027, 1, 10),
        checkout=date(2027, 1, 15),
    )

    assert primeira.conflita_com(sobreposta)
    assert not primeira.conflita_com(encostada)
    assert not primeira.conflita_com(outro_quarto)


def test_hospede_valida_cpf():
    with pytest.raises(DadoInvalido):
        Hospede(1, 'Maria', '123', '(11) 99999-9999')

    with pytest.raises(DadoInvalido):
        Hospede(1, 'Maria', '111.111.111-11', '(11) 99999-9999')

    hospede = Hospede(1, 'Maria', '123.456.789-01', '(11) 99999-9999')
    assert hospede.cpf == '12345678901'
    assert hospede.cpf_formatado == '123.456.789-01'


def test_fluxo_cria_reserva_persiste_e_calcula(
        reserva_controller, quarto_controller, repositorios):
    quarto_controller.criar(301, 'suite')

    criada = reserva_controller.criar({
        'quarto_id': 1,
        'hospede': {
            'nome': 'Ana Souza',
            'cpf': '123.456.789-01',
            'telefone': '(11) 99999-9999',
        },
        'checkin': date(2027, 1, 10),
        'checkout': date(2027, 1, 13),
        'quantidade_hospedes': 4,
    })

    assert criada['id'] == 1
    assert criada['noites'] == 3
    assert criada['valor_total'] == 1815.0
    assert criada['hospede']['cpf'] == '12345678901'
    assert reserva_controller.valor_total(1)['valor_total'] == 1815.0
    assert len(reserva_controller.listar(quarto_id=1)) == 1
    assert len(reserva_controller.listar(cpf='123.456.789-01')) == 1
    assert reserva_controller.listar(cpf='999.999.999-99') == []

    assert repositorios['hospedes'].listar()[0]['nome'] == 'Ana Souza'
    assert repositorios['reservas'].listar()[0]['quarto_id'] == 1

    outro_controller = ReservaController(
        repositorios['reservas'],
        repositorios['quartos'],
        repositorios['hospedes'],
    )
    assert outro_controller.valor_total(1)['valor_total'] == 1815.0


def test_controller_recusa_sobreposicao(
        reserva_controller, quarto_controller):
    quarto_controller.criar(101, 'standard')
    dados = {
        'quarto_id': 1,
        'hospede': {
            'nome': 'Ana Souza',
            'cpf': '123.456.789-01',
            'telefone': '(11) 99999-9999',
        },
        'checkin': date(2027, 1, 10),
        'checkout': date(2027, 1, 15),
        'quantidade_hospedes': 2,
    }
    reserva_controller.criar(dados)

    with pytest.raises(ReservaSobreposta):
        reserva_controller.criar({**dados, 'checkin': date(2027, 1, 14),
                                  'checkout': date(2027, 1, 18)})


def test_controller_atualiza_reserva_sem_conflitar_com_ela_mesma(
        reserva_controller, quarto_controller):
    quarto_controller.criar(101, 'standard')
    criada = reserva_controller.criar({
        'quarto_id': 1,
        'hospede': {
            'nome': 'Ana Souza',
            'cpf': '123.456.789-01',
            'telefone': '(11) 99999-9999',
        },
        'checkin': date(2027, 1, 10),
        'checkout': date(2027, 1, 13),
        'quantidade_hospedes': 2,
    })

    atualizada = reserva_controller.atualizar(criada['id'], {
        'quarto_id': 1,
        'hospede': {
            'nome': 'Ana Souza',
            'cpf': '123.456.789-01',
            'telefone': '(11) 98888-8888',
        },
        'checkin': date(2027, 1, 10),
        'checkout': date(2027, 1, 14),
        'quantidade_hospedes': 2,
    })

    assert atualizada['noites'] == 4
    assert atualizada['valor_total'] == 720.0
    assert atualizada['hospede']['telefone'] == '(11) 98888-8888'


def test_controller_remove_reserva(
        reserva_controller, quarto_controller):
    quarto_controller.criar(101, 'standard')
    criada = reserva_controller.criar({
        'quarto_id': 1,
        'hospede': {
            'nome': 'Ana Souza',
            'cpf': '123.456.789-01',
            'telefone': '(11) 99999-9999',
        },
        'checkin': date(2027, 1, 10),
        'checkout': date(2027, 1, 13),
        'quantidade_hospedes': 2,
    })

    reserva_controller.remover(criada['id'])

    with pytest.raises(ReservaNaoEncontrada):
        reserva_controller.valor_total(criada['id'])


def test_controller_recusa_quarto_inexistente(reserva_controller):
    with pytest.raises(QuartoNaoEncontrado):
        reserva_controller.criar({
            'quarto_id': 99,
            'hospede': {
                'nome': 'Ana Souza',
                'cpf': '123.456.789-01',
                'telefone': '(11) 99999-9999',
            },
            'checkin': date(2027, 1, 10),
            'checkout': date(2027, 1, 13),
            'quantidade_hospedes': 2,
        })


def test_quarto_com_reserva_nao_pode_ser_removido(
        reserva_controller, quarto_controller):
    quarto_controller.criar(101, 'standard')
    reserva_controller.criar({
        'quarto_id': 1,
        'hospede': {
            'nome': 'Ana Souza',
            'cpf': '123.456.789-01',
            'telefone': '(11) 99999-9999',
        },
        'checkin': date(2027, 1, 10),
        'checkout': date(2027, 1, 13),
        'quantidade_hospedes': 2,
    })

    with pytest.raises(QuartoComReservas):
        quarto_controller.remover(1)

import asyncio
import json

from app.models.excecoes import (
    Conflito,
    DadoInvalido,
    ErroDeNegocio,
    NaoEncontrado,
    NumeroQuartoDuplicado,
    QuartoComReservas,
    QuartoNaoEncontrado,
    ReservaNaoEncontrada,
    ReservaSobreposta,
)
from app.routes.erros import (
    tratar_conflito,
    tratar_dado_invalido,
    tratar_erro_negocio,
    tratar_nao_encontrado,
)


def executar(handler, erro):
    return asyncio.run(handler(None, erro))


def test_familias_de_excecoes():
    assert issubclass(NaoEncontrado, ErroDeNegocio)
    assert issubclass(Conflito, ErroDeNegocio)
    assert issubclass(DadoInvalido, ErroDeNegocio)

    assert issubclass(QuartoNaoEncontrado, NaoEncontrado)
    assert issubclass(ReservaNaoEncontrada, NaoEncontrado)
    assert issubclass(NumeroQuartoDuplicado, Conflito)
    assert issubclass(ReservaSobreposta, Conflito)
    assert issubclass(QuartoComReservas, Conflito)


def test_traducao_para_http():
    resposta = executar(tratar_nao_encontrado,
                        QuartoNaoEncontrado('quarto 99 não encontrado'))
    assert resposta.status_code == 404
    assert json.loads(resposta.body)['tipo'] == 'nao_encontrado'

    resposta = executar(tratar_conflito,
                        ReservaSobreposta('período já reservado'))
    assert resposta.status_code == 409
    assert json.loads(resposta.body)['tipo'] == 'conflito'

    resposta = executar(tratar_dado_invalido,
                        DadoInvalido('check-out inválido'))
    assert resposta.status_code == 422
    assert json.loads(resposta.body)['tipo'] == 'dado_invalido'

    resposta = executar(tratar_erro_negocio, ErroDeNegocio('erro genérico'))
    assert resposta.status_code == 422

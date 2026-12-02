from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.models.excecoes import (
    Conflito,
    DadoInvalido,
    ErroDeNegocio,
    NaoEncontrado,
)


async def tratar_nao_encontrado(request: Request, exc: NaoEncontrado):
    return JSONResponse(
        status_code=404,
        content={'erro': str(exc), 'tipo': 'nao_encontrado'},
    )


async def tratar_conflito(request: Request, exc: Conflito):
    return JSONResponse(
        status_code=409,
        content={'erro': str(exc), 'tipo': 'conflito'},
    )


async def tratar_dado_invalido(request: Request, exc: DadoInvalido):
    return JSONResponse(
        status_code=422,
        content={'erro': str(exc), 'tipo': 'dado_invalido'},
    )


async def tratar_erro_negocio(request: Request, exc: ErroDeNegocio):
    """Fallback: nenhuma regra de negocio deve terminar em 500."""
    return JSONResponse(
        status_code=422,
        content={'erro': str(exc), 'tipo': 'erro_de_negocio'},
    )


def registrar_handlers(app: FastAPI):
    """Traduz as excecoes de dominio nos codigos HTTP da API."""
    app.add_exception_handler(NaoEncontrado, tratar_nao_encontrado)
    app.add_exception_handler(Conflito, tratar_conflito)
    app.add_exception_handler(DadoInvalido, tratar_dado_invalido)
    app.add_exception_handler(ErroDeNegocio, tratar_erro_negocio)

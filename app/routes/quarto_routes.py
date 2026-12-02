from fastapi import APIRouter, Response

from app.routes.deps import quarto_controller
from app.routes.schemas import QuartoEntrada, QuartoSaida


router = APIRouter(prefix='/api/quartos', tags=['Quartos'])


@router.get('', response_model=list[QuartoSaida],
            summary='Lista quartos, com filtro opcional por tipo')
def listar(tipo: str | None = None):
    return quarto_controller.listar(tipo)


@router.get('/{quarto_id}', response_model=QuartoSaida,
            summary='Busca um quarto pelo id')
def buscar(quarto_id: int):
    return quarto_controller.buscar(quarto_id)


@router.post('', status_code=201, response_model=QuartoSaida,
             summary='Cadastra um quarto')
def criar(dados: QuartoEntrada):
    return quarto_controller.criar(dados.numero, dados.tipo)


@router.put('/{quarto_id}', response_model=QuartoSaida,
            summary='Altera um quarto')
def atualizar(quarto_id: int, dados: QuartoEntrada):
    return quarto_controller.atualizar(quarto_id, dados.numero, dados.tipo)


@router.delete('/{quarto_id}', status_code=204,
               summary='Remove um quarto sem reservas')
def remover(quarto_id: int):
    quarto_controller.remover(quarto_id)
    return Response(status_code=204)

from fastapi import APIRouter, Response

from app.routes.deps import reserva_controller
from app.routes.schemas import (
    CalculoReservaSaida,
    ReservaEntrada,
    ReservaSaida,
)


router = APIRouter(prefix='/api/reservas', tags=['Reservas'])


@router.get('', response_model=list[ReservaSaida],
            summary='Lista reservas, com filtros por quarto e CPF')
def listar(quarto_id: int | None = None, cpf: str | None = None):
    return reserva_controller.listar(quarto_id, cpf)


@router.post('', status_code=201, response_model=ReservaSaida,
             summary='Cria uma reserva')
def criar(dados: ReservaEntrada):
    return reserva_controller.criar(dados.model_dump())


@router.put('/{reserva_id}', response_model=ReservaSaida,
            summary='Altera uma reserva')
def atualizar(reserva_id: int, dados: ReservaEntrada):
    return reserva_controller.atualizar(reserva_id, dados.model_dump())


@router.delete('/{reserva_id}', status_code=204,
               summary='Remove uma reserva')
def remover(reserva_id: int):
    reserva_controller.remover(reserva_id)
    return Response(status_code=204)


@router.get('/{reserva_id}/valor-total', response_model=CalculoReservaSaida,
            summary='Calcula o valor de uma reserva')
def valor_total(reserva_id: int):
    return reserva_controller.valor_total(reserva_id)

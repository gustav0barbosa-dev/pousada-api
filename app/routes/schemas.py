from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


TipoQuarto = Literal['standard', 'luxo', 'suite']


class QuartoEntrada(BaseModel):
    numero: int = Field(gt=0, description='Número do quarto')
    tipo: TipoQuarto = Field(description='standard, luxo ou suite')


class QuartoSaida(BaseModel):
    id: int
    numero: int
    tipo: str
    capacidade: int
    valor_diaria: float
    descricao: str


class HospedeEntrada(BaseModel):
    nome: str = Field(min_length=3, max_length=100)
    cpf: str = Field(min_length=11, max_length=14,
                     description='CPF com ou sem pontuação')
    telefone: str = Field(min_length=8, max_length=20)


class HospedeSaida(BaseModel):
    id: int
    nome: str
    cpf: str
    telefone: str


class ReservaEntrada(BaseModel):
    quarto_id: int = Field(gt=0)
    hospede: HospedeEntrada
    checkin: date
    checkout: date
    quantidade_hospedes: int = Field(ge=1)


class ReservaSaida(BaseModel):
    id: int
    quarto: QuartoSaida
    hospede: HospedeSaida
    checkin: date
    checkout: date
    noites: int
    quantidade_hospedes: int
    valor_total: float


class CalculoReservaSaida(BaseModel):
    reserva_id: int
    quarto_id: int
    quarto: str
    noites: int
    valor_diaria: float
    valor_total: float

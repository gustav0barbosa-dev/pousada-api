from pathlib import Path

from app.controllers.quarto_controller import QuartoController
from app.controllers.reserva_controller import ReservaController
from app.data.repositorio import RepositorioJson


PASTA_DADOS = Path(__file__).resolve().parent.parent / 'data'

repositorio_quartos = RepositorioJson(PASTA_DADOS / 'quartos.json')
repositorio_hospedes = RepositorioJson(PASTA_DADOS / 'hospedes.json')
repositorio_reservas = RepositorioJson(PASTA_DADOS / 'reservas.json')

quarto_controller = QuartoController(
    repositorio_quartos,
    repositorio_reservas,
)

reserva_controller = ReservaController(
    repositorio_reservas,
    repositorio_quartos,
    repositorio_hospedes,
)

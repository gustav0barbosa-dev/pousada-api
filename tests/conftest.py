import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.controllers.quarto_controller import QuartoController
from app.controllers.reserva_controller import ReservaController
from app.data.repositorio import RepositorioJson


@pytest.fixture
def repositorios(tmp_path):
    return {
        'quartos': RepositorioJson(tmp_path / 'quartos.json'),
        'hospedes': RepositorioJson(tmp_path / 'hospedes.json'),
        'reservas': RepositorioJson(tmp_path / 'reservas.json'),
    }


@pytest.fixture
def quarto_controller(repositorios):
    return QuartoController(
        repositorios['quartos'],
        repositorios['reservas'],
    )


@pytest.fixture
def reserva_controller(repositorios):
    return ReservaController(
        repositorios['reservas'],
        repositorios['quartos'],
        repositorios['hospedes'],
    )

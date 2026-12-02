from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.erros import registrar_handlers
from app.routes.quarto_routes import router as quarto_router
from app.routes.reserva_routes import router as reserva_router


app = FastAPI(
    title='Pousada API',
    version='1.0',
    description=(
        'CRUD de controle de uma pousada: quartos, hóspedes e reservas, '
        'com cálculo polimórfico do valor da hospedagem.'
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*'],
)

registrar_handlers(app)

app.include_router(quarto_router)
app.include_router(reserva_router)

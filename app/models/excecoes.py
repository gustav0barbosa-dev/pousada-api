"""Excecoes de negocio da Pousada API.

Toda regra de dominio levanta uma subclasse de ErroDeNegocio. A camada de
rotas traduz cada familia no codigo HTTP correspondente, evitando respostas
500 para erros previsiveis.
"""


class ErroDeNegocio(Exception):
    """Base de todos os erros de negocio da aplicacao."""

    def __init__(self, mensagem):
        self.mensagem = mensagem
        super().__init__(mensagem)


class NaoEncontrado(ErroDeNegocio):
    """Recurso inexistente. A rota responde 404."""


class Conflito(ErroDeNegocio):
    """A operacao conflita com o estado atual. A rota responde 409."""


class DadoInvalido(ErroDeNegocio):
    """O dado recebido viola uma regra de dominio. A rota responde 422."""


# --- erros especificos, todos dentro de uma das tres familias acima ---
class QuartoNaoEncontrado(NaoEncontrado):
    """Quarto procurado nao existe."""


class ReservaNaoEncontrada(NaoEncontrado):
    """Reserva procurada nao existe."""


class NumeroQuartoDuplicado(Conflito):
    """Ja existe outro quarto com o mesmo numero."""


class ReservaSobreposta(Conflito):
    """O periodo conflita com outra reserva do mesmo quarto."""


class QuartoComReservas(Conflito):
    """O quarto possui reservas e por isso nao pode ser removido."""

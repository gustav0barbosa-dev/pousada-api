import re
from datetime import date

from app.models.excecoes import (
    DadoInvalido,
    QuartoNaoEncontrado,
    ReservaNaoEncontrada,
    ReservaSobreposta,
)
from app.models.hospede import Hospede
from app.models.quarto import criar_quarto
from app.models.reserva import Reserva


class ReservaController:
    """Regras de aplicacao das reservas.

    Orquestra os repositorios de reservas, quartos e hospedes. As regras de
    capacidade, periodo, sobreposicao e calculo ficam nos models.
    """

    def __init__(self, repositorio, repositorio_quartos,
                 repositorio_hospedes):
        self._repositorio = repositorio
        self._quartos = repositorio_quartos
        self._hospedes = repositorio_hospedes

    def listar(self, quarto_id=None, cpf=None):
        reservas = self._repositorio.listar()

        if quarto_id is not None:
            reservas = [
                reserva for reserva in reservas
                if reserva.get('quarto_id') == quarto_id
            ]

        if cpf is not None:
            digitos = re.sub(r'\D', '', str(cpf))
            hospedes = {h['id']: h for h in self._hospedes.listar()}
            reservas = [
                reserva for reserva in reservas
                if hospedes.get(reserva.get('hospede_id'), {}).get('cpf')
                == digitos
            ]

        return [self._para_saida(r) for r in reservas]

    def criar(self, dados):
        quarto = self._obter_quarto(dados['quarto_id'])
        hospede = self._obter_hospede(dados['hospede'])

        reserva = Reserva(
            None,
            quarto,
            hospede,
            dados['checkin'],
            dados['checkout'],
            dados['quantidade_hospedes'],
        )
        self._verificar_conflito(reserva)

        salvo = self._repositorio.salvar(self._para_registro(reserva))
        return self._para_saida(salvo)

    def atualizar(self, id, dados):
        self._buscar_registro(id)
        quarto = self._obter_quarto(dados['quarto_id'])
        hospede = self._obter_hospede(dados['hospede'])

        reserva = Reserva(
            id,
            quarto,
            hospede,
            dados['checkin'],
            dados['checkout'],
            dados['quantidade_hospedes'],
        )
        self._verificar_conflito(reserva)

        salvo = self._repositorio.salvar(self._para_registro(reserva))
        return self._para_saida(salvo)

    def remover(self, id):
        self._buscar_registro(id)
        self._repositorio.remover(id)

    def valor_total(self, id):
        reserva = self._montar(self._buscar_registro(id))
        return {
            'reserva_id': reserva.id,
            'quarto_id': reserva.quarto.id,
            'quarto': reserva.quarto.descricao,
            'noites': reserva.noites,
            'valor_diaria': reserva.quarto.valor_diaria,
            'valor_total': reserva.valor_total(),
        }

    # --- apoio ---
    def _buscar_registro(self, id):
        registro = self._repositorio.buscar(id)
        if registro is None:
            raise ReservaNaoEncontrada(f'reserva {id} não encontrada')
        return registro

    def _obter_quarto(self, quarto_id):
        registro = self._quartos.buscar(quarto_id)
        if registro is None:
            raise QuartoNaoEncontrado(f'quarto {quarto_id} não encontrado')
        return criar_quarto(registro['id'], registro['numero'],
                            registro['tipo'])

    def _obter_hospede(self, dados):
        hospede = Hospede(None, dados['nome'], dados['cpf'],
                          dados['telefone'])

        for registro in self._hospedes.listar():
            if registro.get('cpf') == hospede.cpf:
                salvo = self._hospedes.salvar({
                    'id': registro['id'],
                    'nome': hospede.nome,
                    'cpf': hospede.cpf,
                    'telefone': hospede.telefone,
                })
                return Hospede(salvo['id'], salvo['nome'], salvo['cpf'],
                               salvo['telefone'])

        salvo = self._hospedes.salvar({
            'nome': hospede.nome,
            'cpf': hospede.cpf,
            'telefone': hospede.telefone,
        })
        return Hospede(salvo['id'], salvo['nome'], salvo['cpf'],
                       salvo['telefone'])

    def _verificar_conflito(self, reserva):
        for registro in self._repositorio.listar():
            if registro.get('id') == reserva.id:
                continue
            if reserva.conflita_com(self._montar(registro)):
                raise ReservaSobreposta(
                    f'o quarto {reserva.quarto.numero} já está reservado '
                    f'no período informado')

    def _montar(self, registro):
        quarto = self._obter_quarto(registro['quarto_id'])
        dados_hospede = self._hospedes.buscar(registro['hospede_id'])
        if dados_hospede is None:
            raise DadoInvalido(
                f'hóspede {registro["hospede_id"]} da reserva não encontrado')
        hospede = Hospede(
            dados_hospede['id'],
            dados_hospede['nome'],
            dados_hospede['cpf'],
            dados_hospede['telefone'],
        )
        try:
            checkin = date.fromisoformat(registro['checkin'])
            checkout = date.fromisoformat(registro['checkout'])
        except ValueError as erro:
            raise DadoInvalido(
                f'reserva {registro.get("id")} possui data inválida: {erro}')
        return Reserva(
            registro['id'],
            quarto,
            hospede,
            checkin,
            checkout,
            registro['quantidade_hospedes'],
        )

    def _para_registro(self, reserva):
        return {
            'id': reserva.id,
            'quarto_id': reserva.quarto.id,
            'hospede_id': reserva.hospede.id,
            'checkin': reserva.checkin.isoformat(),
            'checkout': reserva.checkout.isoformat(),
            'quantidade_hospedes': reserva.quantidade_hospedes,
        }

    def _para_saida(self, registro):
        reserva = self._montar(registro)
        return {
            'id': reserva.id,
            'quarto': self._quarto_para_saida(reserva.quarto),
            'hospede': {
                'id': reserva.hospede.id,
                'nome': reserva.hospede.nome,
                'cpf': reserva.hospede.cpf,
                'telefone': reserva.hospede.telefone,
            },
            'checkin': reserva.checkin,
            'checkout': reserva.checkout,
            'noites': reserva.noites,
            'quantidade_hospedes': reserva.quantidade_hospedes,
            'valor_total': reserva.valor_total(),
        }

    def _quarto_para_saida(self, quarto):
        return {
            'id': quarto.id,
            'numero': quarto.numero,
            'tipo': quarto.tipo,
            'capacidade': quarto.capacidade,
            'valor_diaria': quarto.valor_diaria,
            'descricao': quarto.descricao,
        }

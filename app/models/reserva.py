from datetime import date

from app.models.excecoes import DadoInvalido


class Reserva:
    """Reserva compoe um Quarto e um Hospede.

    O metodo valor_total() chama o calculo do quarto sem saber qual e a
    filha concreta. Assim, a Suite pode cobrar taxa de servico enquanto
    Standard e Luxo mantem o calculo normal, tudo pelo mesmo metodo.
    """

    def __init__(self, id, quarto, hospede, checkin, checkout,
                 quantidade_hospedes):
        self._id = id
        self._quarto = quarto
        self._hospede = hospede
        self._checkin = None
        self._checkout = None
        self._quantidade_hospedes = None
        self.checkin = checkin
        self.checkout = checkout
        self.quantidade_hospedes = quantidade_hospedes

    # --- leitura ---
    @property
    def id(self):
        return self._id

    @property
    def quarto(self):
        return self._quarto

    @property
    def hospede(self):
        return self._hospede

    @property
    def checkin(self):
        return self._checkin

    @checkin.setter
    def checkin(self, valor):
        if not isinstance(valor, date):
            raise DadoInvalido('check-in deve ser uma data')
        self._checkin = valor
        self._validar_periodo_se_completo()

    @property
    def checkout(self):
        return self._checkout

    @checkout.setter
    def checkout(self, valor):
        if not isinstance(valor, date):
            raise DadoInvalido('check-out deve ser uma data')
        self._checkout = valor
        self._validar_periodo_se_completo()

    @property
    def quantidade_hospedes(self):
        return self._quantidade_hospedes

    @quantidade_hospedes.setter
    def quantidade_hospedes(self, valor):
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise DadoInvalido('quantidade de hóspedes deve ser um inteiro')
        if valor < 1:
            raise DadoInvalido('a reserva precisa de pelo menos 1 hóspede')
        if hasattr(self, '_quarto'):
            self._quarto.validar_capacidade(valor)
        self._quantidade_hospedes = valor

    @property
    def noites(self):
        return (self._checkout - self._checkin).days

    # --- regras e calculo ---
    def _validar_periodo_se_completo(self):
        if self._checkin is not None and self._checkout is not None:
            if self._checkout <= self._checkin:
                raise DadoInvalido(
                    'check-out deve ser posterior ao check-in')

    def valor_total(self):
        """Chamada polimorfica: cada tipo de quarto sabe se cobrar."""
        return self._quarto.calcular_hospedagem(self.noites)

    def conflita_com(self, outra):
        """Dois periodos do mesmo quarto nao podem se sobrepor.

        O intervalo e tratado como [check-in, check-out): uma reserva que
        termina no dia em que outra comeca nao conflita.
        """
        if self._quarto.id != outra._quarto.id:
            return False
        return (self._checkin < outra._checkout
                and outra._checkin < self._checkout)

    def __repr__(self):
        return (f'Reserva({self._id}, quarto={self._quarto.numero}, '
                f'{self._checkin} a {self._checkout})')

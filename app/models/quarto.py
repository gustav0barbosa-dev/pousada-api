from abc import ABC, abstractmethod

from app.models.excecoes import DadoInvalido


class Quarto(ABC):
    """Topo da hierarquia dos quartos.

    A classe e abstrata: nao pode ser instanciada e obriga cada filha a
    implementar calcular_hospedagem(). As constantes de classe guardam os
    valores que mudam de um tipo de quarto para outro.
    """

    TIPO = ''
    CAPACIDADE_MAXIMA = 0
    VALOR_DIARIA = 0.0

    def __init__(self, id, numero):
        self._id = id
        self.numero = numero

    # --- leitura ---
    @property
    def id(self):
        return self._id

    @property
    def numero(self):
        return self._numero

    @numero.setter
    def numero(self, valor):
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise DadoInvalido('numero do quarto deve ser um inteiro')
        if valor <= 0:
            raise DadoInvalido('numero do quarto deve ser maior que zero')
        self._numero = valor

    @property
    def tipo(self):
        return self.TIPO

    @property
    def capacidade(self):
        return self.CAPACIDADE_MAXIMA

    @property
    def valor_diaria(self):
        return self.VALOR_DIARIA

    @property
    def descricao(self):
        return (f'{self.tipo.capitalize()} nº {self.numero} — até '
                f'{self.capacidade} hóspedes')

    # --- regras compartilhadas ---
    def validar_capacidade(self, quantidade):
        if isinstance(quantidade, bool) or not isinstance(quantidade, int):
            raise DadoInvalido('quantidade de hóspedes deve ser um inteiro')
        if quantidade < 1:
            raise DadoInvalido('a reserva precisa de pelo menos 1 hóspede')
        if quantidade > self.capacidade:
            raise DadoInvalido(
                f'o quarto {self.numero} ({self.tipo}) comporta no máximo '
                f'{self.capacidade} hóspedes')

    def _valor_base(self, noites):
        if isinstance(noites, bool) or not isinstance(noites, int):
            raise DadoInvalido('a quantidade de noites deve ser um inteiro')
        if noites < 1:
            raise DadoInvalido('a hospedagem precisa de pelo menos 1 diária')
        return round(self.valor_diaria * noites, 2)

    @abstractmethod
    def calcular_hospedagem(self, noites):
        """Cada filha implementa a propria forma de cobrar a hospedagem."""

    def __repr__(self):
        return f'{self.__class__.__name__}({self.numero})'


class Standard(Quarto):
    """Quarto simples, para até duas pessoas."""

    TIPO = 'standard'
    CAPACIDADE_MAXIMA = 2
    VALOR_DIARIA = 180.00

    def __init__(self, id, numero):
        super().__init__(id, numero)

    def calcular_hospedagem(self, noites):
        return self._valor_base(noites)


class Luxo(Quarto):
    """Quarto de luxo, para até três pessoas."""

    TIPO = 'luxo'
    CAPACIDADE_MAXIMA = 3
    VALOR_DIARIA = 320.00

    def __init__(self, id, numero):
        super().__init__(id, numero)

    def calcular_hospedagem(self, noites):
        return self._valor_base(noites)


class Suite(Quarto):
    """Suíte para até quatro pessoas, com taxa de serviço de 10%."""

    TIPO = 'suite'
    CAPACIDADE_MAXIMA = 4
    VALOR_DIARIA = 550.00
    TAXA_SERVICO = 0.10

    def __init__(self, id, numero):
        super().__init__(id, numero)

    def calcular_hospedagem(self, noites):
        base = self._valor_base(noites)
        return round(base * (1 + self.TAXA_SERVICO), 2)

    @property
    def descricao(self):
        return (super().descricao
                + ' — inclui 10% de taxa de serviço')


# O valor do dicionario e a propria classe. A fabrica evita ifs de tipo.
TIPOS = {
    'standard': Standard,
    'luxo': Luxo,
    'suite': Suite,
}


def criar_quarto(id, numero, tipo):
    """Cria a filha correta a partir do tipo textual guardado no JSON."""
    chave = str(tipo).strip().lower()
    if chave not in TIPOS:
        raise DadoInvalido(
            'tipo de quarto inválido: use "standard", "luxo" ou "suite"')
    return TIPOS[chave](id, numero)

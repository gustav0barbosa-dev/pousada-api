import re

from app.models.excecoes import DadoInvalido


class Hospede:
    """Hospede que compoe a reserva.

    O CPF e normalizado para apenas digitos e validado no setter. A reserva
    guarda o objeto Hospede, e nao apenas o id.
    """

    def __init__(self, id, nome, cpf, telefone):
        self._id = id
        self.nome = nome
        self.cpf = cpf
        self.telefone = telefone

    @property
    def id(self):
        return self._id

    @property
    def nome(self):
        return self._nome

    @nome.setter
    def nome(self, valor):
        if not isinstance(valor, str) or not valor.strip():
            raise DadoInvalido('nome do hóspede não pode ser vazio')
        if len(valor.strip()) < 3:
            raise DadoInvalido('nome do hóspede deve ter pelo menos 3 letras')
        self._nome = valor.strip()

    @property
    def cpf(self):
        return self._cpf

    @cpf.setter
    def cpf(self, valor):
        digitos = re.sub(r'\D', '', str(valor))
        if len(digitos) != 11:
            raise DadoInvalido('CPF deve ter 11 dígitos')
        if len(set(digitos)) == 1:
            raise DadoInvalido('CPF inválido')
        self._cpf = digitos

    @property
    def cpf_formatado(self):
        return (f'{self._cpf[:3]}.{self._cpf[3:6]}.'
                f'{self._cpf[6:9]}-{self._cpf[9:]}')

    @property
    def telefone(self):
        return self._telefone

    @telefone.setter
    def telefone(self, valor):
        digitos = re.sub(r'\D', '', str(valor))
        if len(digitos) < 8:
            raise DadoInvalido('telefone deve ter pelo menos 8 dígitos')
        self._telefone = str(valor).strip()

    def __repr__(self):
        return f'Hospede({self._nome}, {self._cpf_formatado})'

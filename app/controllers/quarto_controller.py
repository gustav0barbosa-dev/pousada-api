from app.models.excecoes import (
    NumeroQuartoDuplicado,
    QuartoComReservas,
    QuartoNaoEncontrado,
)
from app.models.quarto import criar_quarto


class QuartoController:
    """Regras de aplicacao dos quartos.

    O controller chama os models e o repositorio. Nao conhece FastAPI nem
    devolve codigo HTTP.
    """

    def __init__(self, repositorio, repositorio_reservas):
        self._repositorio = repositorio
        self._reservas = repositorio_reservas

    def listar(self, tipo=None):
        registros = self._repositorio.listar()
        if tipo is not None:
            filtro = tipo.strip().lower()
            registros = [
                registro for registro in registros
                if str(registro.get('tipo', '')).lower() == filtro
            ]
        return [self._para_saida(self._montar(r)) for r in registros]

    def buscar(self, id):
        return self._para_saida(self._montar(self._buscar_registro(id)))

    def criar(self, numero, tipo):
        self._validar_numero_unico(numero)
        quarto = criar_quarto(None, numero, tipo)
        salvo = self._repositorio.salvar({
            'numero': quarto.numero,
            'tipo': quarto.tipo,
        })
        return self._para_saida(self._montar(salvo))

    def atualizar(self, id, numero, tipo):
        atual = self._buscar_registro(id)
        self._validar_numero_unico(numero, ignorar_id=id)
        quarto = criar_quarto(id, numero, tipo)
        if (atual.get('tipo') != quarto.tipo
                and any(r.get('quarto_id') == id
                        for r in self._reservas.listar())):
            raise QuartoComReservas(
                'não é possível alterar o tipo de um quarto que possui '
                'reservas')
        salvo = self._repositorio.salvar({
            'id': id,
            'numero': quarto.numero,
            'tipo': quarto.tipo,
        })
        return self._para_saida(self._montar(salvo))

    def remover(self, id):
        self._buscar_registro(id)
        if any(r.get('quarto_id') == id for r in self._reservas.listar()):
            raise QuartoComReservas(
                f'quarto {id} possui reservas e não pode ser removido')
        self._repositorio.remover(id)

    # --- apoio ---
    def _buscar_registro(self, id):
        registro = self._repositorio.buscar(id)
        if registro is None:
            raise QuartoNaoEncontrado(f'quarto {id} não encontrado')
        return registro

    def _validar_numero_unico(self, numero, ignorar_id=None):
        for registro in self._repositorio.listar():
            if (registro.get('numero') == numero
                    and registro.get('id') != ignorar_id):
                raise NumeroQuartoDuplicado(
                    f'já existe um quarto com o número {numero}')

    def _montar(self, registro):
        return criar_quarto(registro['id'], registro['numero'],
                            registro['tipo'])

    def _para_saida(self, quarto):
        return {
            'id': quarto.id,
            'numero': quarto.numero,
            'tipo': quarto.tipo,
            'capacidade': quarto.capacidade,
            'valor_diaria': quarto.valor_diaria,
            'descricao': quarto.descricao,
        }

import json
from abc import ABC, abstractmethod
from pathlib import Path
from threading import Lock


class Repositorio(ABC):
    """Contrato de persistencia usado pelos controllers.

    A aplicacao conhece apenas esta interface; a implementacao JSON fica
    isolada em RepositorioJson.
    """

    @abstractmethod
    def listar(self):
        """Devolve todos os registros."""

    @abstractmethod
    def buscar(self, id):
        """Devolve o registro com o id informado ou None."""

    @abstractmethod
    def salvar(self, registro):
        """Insere ou atualiza um registro e devolve o registro salvo."""

    @abstractmethod
    def remover(self, id):
        """Remove o registro com o id informado."""


class RepositorioJson(Repositorio):
    """Persistencia simples em um arquivo JSON.

    Cada entidade tem seu proprio arquivo em app/data/. O id e gerado
    automaticamente quando o registro chega sem id. A escrita usa um arquivo
    temporario para nao corromper o JSON caso o processo seja interrompido.
    """

    def __init__(self, caminho):
        self._caminho = Path(caminho)
        self._caminho.parent.mkdir(parents=True, exist_ok=True)
        self._lock = Lock()
        if not self._caminho.exists():
            self._escrever_sem_lock([])

    @property
    def caminho(self):
        return self._caminho

    def _ler_sem_lock(self):
        if not self._caminho.exists():
            return []
        try:
            with self._caminho.open(encoding='utf-8') as arquivo:
                dados = json.load(arquivo)
        except (json.JSONDecodeError, OSError):
            return []
        return dados if isinstance(dados, list) else []

    def _escrever_sem_lock(self, registros):
        temporario = self._caminho.with_suffix(self._caminho.suffix + '.tmp')
        with temporario.open('w', encoding='utf-8') as arquivo:
            json.dump(registros, arquivo, ensure_ascii=False, indent=2)
        temporario.replace(self._caminho)

    def listar(self):
        with self._lock:
            return [dict(registro) for registro in self._ler_sem_lock()]

    def buscar(self, id):
        with self._lock:
            for registro in self._ler_sem_lock():
                if registro.get('id') == id:
                    return dict(registro)
        return None

    def salvar(self, registro):
        with self._lock:
            registros = self._ler_sem_lock()
            novo = dict(registro)
            if novo.get('id') is None:
                novo['id'] = max(
                    (r.get('id', 0) for r in registros), default=0) + 1

            for indice, atual in enumerate(registros):
                if atual.get('id') == novo['id']:
                    registros[indice] = novo
                    break
            else:
                registros.append(novo)

            self._escrever_sem_lock(registros)
            return dict(novo)

    def remover(self, id):
        with self._lock:
            registros = [
                registro for registro in self._ler_sem_lock()
                if registro.get('id') != id
            ]
            self._escrever_sem_lock(registros)

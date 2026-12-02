from app.data.repositorio import RepositorioJson


def test_salva_com_id_automatico_e_persiste(tmp_path):
    caminho = tmp_path / 'registros.json'
    repositorio = RepositorioJson(caminho)

    primeiro = repositorio.salvar({'nome': 'primeiro'})
    segundo = repositorio.salvar({'nome': 'segundo'})

    assert primeiro['id'] == 1
    assert segundo['id'] == 2
    assert caminho.exists()

    recarregado = RepositorioJson(caminho)
    assert recarregado.listar() == [primeiro, segundo]


def test_atualiza_e_remove(tmp_path):
    repositorio = RepositorioJson(tmp_path / 'registros.json')
    criado = repositorio.salvar({'nome': 'antigo'})

    atualizado = repositorio.salvar({'id': criado['id'], 'nome': 'novo'})

    assert atualizado['id'] == criado['id']
    assert repositorio.buscar(criado['id'])['nome'] == 'novo'

    repositorio.remover(criado['id'])

    assert repositorio.buscar(criado['id']) is None
    assert repositorio.listar() == []

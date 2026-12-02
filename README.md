# Pousada API

Backend completo de controle de uma pousada, desenvolvido em Python com
FastAPI e organizado nas quatro camadas do projeto de referência:
`routes → controllers → models → data`.

O sistema faz o CRUD de quartos e reservas, mantém os hóspedes associados às
reservas, calcula o valor da hospedagem de forma polimórfica e persiste tudo
em arquivos JSON. Não utiliza banco de dados.

## Tema e regras de negócio

Tema: **Pousada** (`Quarto → Standard, Luxo, Suite`; `Reserva` compõe
`Quarto` e `Hóspede`).

| Regra | Descrição |
|---|---|
| RN01 | A diária depende do tipo do quarto: Standard R$ 180,00, Luxo R$ 320,00 e Suíte R$ 550,00. |
| RN02 | O valor total da reserva é `diária × noites`. Na Suíte, o cálculo polimórfico acrescenta 10% de taxa de serviço. |
| RN03 | A capacidade máxima é de 2 hóspedes no Standard, 3 no Luxo e 4 na Suíte. |
| RN04 | Duas reservas do mesmo quarto não podem se sobrepor. O intervalo é tratado como `[check-in, check-out)`, então uma reserva que termina no dia em que outra começa não conflita. |
| RN05 | O check-out precisa ser posterior ao check-in, garantindo pelo menos uma diária. |
| RN06 | O número do quarto precisa ser positivo e único. |
| RN07 | O hóspede precisa ter nome, CPF com 11 dígitos (não pode ser uma sequência repetida) e telefone com pelo menos 8 dígitos. O CPF é normalizado para apenas números. |
| RN08 | Um quarto que possui reservas não pode ser removido nem ter o tipo alterado. |

## Diagrama de classes

```mermaid
classDiagram
    class Quarto {
        <<abstract>>
        -int _id
        -int _numero
        +str TIPO$
        +int CAPACIDADE_MAXIMA$
        +float VALOR_DIARIA$
        +int id
        +int numero
        +str tipo
        +int capacidade
        +float valor_diaria
        +str descricao
        +validar_capacidade(quantidade)
        +calcular_hospedagem(noites)* float
    }
    class Standard {
        +TIPO = standard
        +CAPACIDADE_MAXIMA = 2
        +VALOR_DIARIA = 180.0
        +calcular_hospedagem(noites) float
    }
    class Luxo {
        +TIPO = luxo
        +CAPACIDADE_MAXIMA = 3
        +VALOR_DIARIA = 320.0
        +calcular_hospedagem(noites) float
    }
    class Suite {
        +TIPO = suite
        +CAPACIDADE_MAXIMA = 4
        +VALOR_DIARIA = 550.0
        +TAXA_SERVICO = 0.10
        +calcular_hospedagem(noites) float
    }
    class Hospede {
        -int _id
        -str _nome
        -str _cpf
        -str _telefone
        +str nome
        +str cpf
        +str cpf_formatado
        +str telefone
    }
    class Reserva {
        -int _id
        -Quarto _quarto
        -Hospede _hospede
        -date _checkin
        -date _checkout
        -int _quantidade_hospedes
        +int noites
        +float valor_total()
        +bool conflita_com(outra)
    }

    Quarto <|-- Standard
    Quarto <|-- Luxo
    Quarto <|-- Suite
    Reserva *-- "1" Quarto : compõe
    Reserva *-- "1" Hospede : compõe
```

Leitura do diagrama: `Quarto` é a classe abstrata da hierarquia e define o
método abstrato `calcular_hospedagem()`. As três filhas herdam dela, chamam
`super().__init__()` e implementam o cálculo. `Reserva` é uma composição:
guarda um objeto `Quarto` e um objeto `Hospede`, e usa esses objetos em
`valor_total()` e `conflita_com()`. O losango preenchido representa a
composição da reserva com o quarto e com o hóspede.

## Decisões de POO

- **Classe abstrata:** `Quarto` herda de `ABC` e possui o método abstrato
  `calcular_hospedagem()`. Tentar instanciá-la diretamente levanta
  `TypeError`, comportamento coberto por teste.
- **Herança:** `Standard`, `Luxo` e `Suite` herdam de `Quarto`, chamam
  `super().__init__(id, numero)` e alteram as constantes de classe.
- **Polimorfismo:** `Reserva.valor_total()` chama
  `self._quarto.calcular_hospedagem(self.noites)`. O controller e a reserva
  não verificam o tipo do quarto com `if` ou `isinstance`.
- **Encapsulamento:** os atributos são protegidos (`_nome`, `_numero`,
  `_checkin` etc.) e expostos por `@property`. Os setters validam os dados:
  número positivo, nome não vazio, CPF com 11 dígitos, check-out posterior
  ao check-in e capacidade do quarto.
- **Composição:** `Reserva` recebe os objetos `Quarto` e `Hospede`, guarda
  referências a eles e usa os dois no cálculo e na validação. Não é herança,
  porque uma reserva não é um quarto nem um hóspede.
- **Exceções próprias:** `ErroDeNegocio` é a base; `NaoEncontrado`,
  `Conflito` e `DadoInvalido` são as três famílias traduzidas para 404, 409
  e 422. As regras de negócio nunca terminam em 500.
- **Persistência:** `Repositorio` é uma classe abstrata e `RepositorioJson`
  é a implementação que grava em `app/data/*.json`.

## Estrutura do projeto

```text
crud_pousada/
├── main.py
├── requirements.txt
├── README.md
├── app/
│   ├── data/
│   │   ├── quartos.json
│   │   ├── hospedes.json
│   │   ├── reservas.json
│   │   └── repositorio.py
│   ├── models/
│   │   ├── excecoes.py
│   │   ├── hospede.py
│   │   ├── quarto.py
│   │   └── reserva.py
│   ├── controllers/
│   │   ├── quarto_controller.py
│   │   └── reserva_controller.py
│   └── routes/
│       ├── deps.py
│       ├── erros.py
│       ├── quarto_routes.py
│       ├── reserva_routes.py
│       └── schemas.py
└── tests/
    ├── conftest.py
    ├── test_erros.py
    ├── test_quarto.py
    ├── test_repositorio.py
    └── test_reserva.py
```

Fluxo de uma requisição: `main.py → routes → controllers → models/data`.
As rotas apenas recebem a requisição, validam o formato com Pydantic e
devolvem a resposta; as regras ficam nos models e a orquestração nos
controllers. Os models não importam FastAPI.

## Como executar

Requer Python 3.10 ou superior.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Em Linux ou macOS, ative o ambiente com `source .venv/bin/activate`.
Com a API em execução, acesse `http://127.0.0.1:8000/docs` para testar pelo
Swagger.

Os arquivos `app/data/quartos.json`, `app/data/hospedes.json` e
`app/data/reservas.json` são criados automaticamente quando não existem. O
repositório já inclui quatro quartos de exemplo (dois Standard, um Luxo e
uma Suíte).

## Endpoints

São dez rotas de negócio.

| Método | Rota | Descrição | Respostas |
|---|---|---|---|
| `GET` | `/api/quartos?tipo=standard` | Lista quartos, com filtro opcional por tipo. | 200 |
| `GET` | `/api/quartos/{id}` | Busca um quarto pelo id. | 200, 404 |
| `POST` | `/api/quartos` | Cadastra um quarto. | 201, 409, 422 |
| `PUT` | `/api/quartos/{id}` | Altera número e tipo do quarto. | 200, 404, 409, 422 |
| `DELETE` | `/api/quartos/{id}` | Remove um quarto sem reservas. | 204, 404, 409 |
| `GET` | `/api/reservas?quarto_id=1&cpf=...` | Lista reservas, com filtros opcionais. | 200 |
| `POST` | `/api/reservas` | Cria uma reserva e cadastra/atualiza o hóspede. | 201, 404, 409, 422 |
| `PUT` | `/api/reservas/{id}` | Altera uma reserva. | 200, 404, 409, 422 |
| `DELETE` | `/api/reservas/{id}` | Remove uma reserva. | 204, 404 |
| `GET` | `/api/reservas/{id}/valor-total` | Calcula o valor da reserva de forma polimórfica. | 200, 404 |

### Exemplos

`POST /api/quartos`:

```json
{
  "numero": 401,
  "tipo": "suite"
}
```

`POST /api/reservas`:

```json
{
  "quarto_id": 4,
  "hospede": {
    "nome": "Ana Souza",
    "cpf": "123.456.789-01",
    "telefone": "(11) 99999-9999"
  },
  "checkin": "2027-01-10",
  "checkout": "2027-01-13",
  "quantidade_hospedes": 4
}
```

Resposta de `GET /api/reservas/1/valor-total` para uma Suíte de 3 noites:

```json
{
  "reserva_id": 1,
  "quarto_id": 4,
  "quarto": "Suite nº 301 — até 4 hóspedes — inclui 10% de taxa de serviço",
  "noites": 3,
  "valor_diaria": 550.0,
  "valor_total": 1815.0
}
```

## Erros

| Exceção | HTTP | Quando acontece |
|---|---|---|
| `QuartoNaoEncontrado`, `ReservaNaoEncontrada` | 404 | O id informado não existe. |
| `NumeroQuartoDuplicado` | 409 | Já existe um quarto com o número informado. |
| `ReservaSobreposta` | 409 | O período conflita com outra reserva do mesmo quarto. |
| `QuartoComReservas` | 409 | Tentativa de remover um quarto que possui reservas ou de alterar o tipo dele nessa situação. |
| `DadoInvalido` | 422 | Capacidade excedida, datas inválidas, CPF inválido, tipo de quarto desconhecido etc. |
| Erro de validação do Pydantic | 422 | Corpo da requisição com formato ou tipo incorreto. |

## Testes

```powershell
python -m pytest -q
```

A suíte cobre:

- impossibilidade de instanciar a classe abstrata `Quarto`;
- herança e implementação do cálculo pelas três filhas;
- polimorfismo do valor da hospedagem e taxa de serviço da Suíte;
- capacidade máxima por tipo e validação do número do quarto;
- composição da reserva com quarto e hóspede;
- período inválido, sobreposição de reservas e capacidade excedida;
- validação de CPF e normalização;
- CRUD de quartos e reservas pelos controllers;
- persistência e recarga dos dados em JSON;
- tradução das exceções para 404, 409 e 422.

## Persistência e limitações

- Não há banco de dados. Cada entidade é gravada em seu arquivo JSON em
  `app/data/`.
- Os dados continuam disponíveis depois de reiniciar o servidor.
- Ao remover uma reserva, o hóspede permanece no arquivo de hóspedes, pois
  pode ter outras reservas ou histórico.
- O tipo de um quarto só pode ser alterado enquanto ele não tiver
  reservas, evitando mudar retroativamente a diária e a capacidade de uma
  hospedagem já registrada.

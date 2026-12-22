# PyFlix

Plataforma de streaming simulada, desenvolvida como projeto de aprendizado em Python 3.12+.
A Fase 1 implementa o domínio puro; a Fase 2 adiciona casos de uso, DTOs e um adaptador de catálogo
em memória para exercitar a aplicação sem banco de dados nem transporte HTTP.

## Arquitetura

As dependências apontam para o centro do sistema, seguindo Clean Architecture / Ports & Adapters:

```text
interface (HTTP/FastAPI) ──> application (casos de uso) ──> domain (regras puras)
infrastructure (banco/cache/adaptadores) ──> implementa ports definidos no núcleo
```

- **Domain:** entidades, value objects, exceções e contratos de repositório. Não importa FastAPI,
  SQLAlchemy ou bibliotecas externas.
- **Application:** casos de uso e DTOs; orquestra operações usando abstrações do domínio.
- **Infrastructure:** implementações concretas de persistência e integrações externas.
- **Interface:** rotas, schemas, dependências de injeção e conversão de erros HTTP.

A estrutura reserva espaço para as fases seguintes. O código Python inclui comentários didáticos
junto às declarações e operações importantes para explicar sintaxe, tipagem e princípios SOLID.

## Requisitos

- Python 3.12 ou superior
- `uv` (recomendado) ou `pip`

## Instalação

Com `uv`:

```bash
uv sync --extra dev
```

Com `pip` e ambiente virtual:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
python -m pip install -e '.[dev]'
```

## Comandos úteis

```bash
pytest --cov=pyflix --cov-report=term-missing
mypy
ruff check .
ruff format --check .
```

A suíte exige pelo menos 90% de cobertura. Executar `pytest` simples valida os testes sem calcular
cobertura; `mypy` aplica tipagem estrita conforme a configuração do projeto.

## Fase 1 — Domínio

Value objects imutáveis e autovalidados: `Email`, `Duracao`, `Avaliacao` e
`ClassificacaoIndicativa`. Entidades: `Filme`, `Episodio`, `Serie` (raiz de agregado), `Usuario` e
`Perfil`; `Midia` define um contrato abstrato para substituição polimórfica. O perfil infantil só
permite conteúdo classificado como Livre ou 10 anos, e cada usuário pode manter até cinco perfis.

## Fase 2 — Aplicação

- `BuscarMidiaPorId` e `ListarCatalogo` dependem somente do protocolo de leitura.
- `SalvarMidia` e `RemoverMidia` dependem somente do protocolo de escrita.
- DTOs imutáveis formam a fronteira de saída da aplicação; o adaptador `CatalogoEmMemoria`
  implementa os dois contratos sem introduzir dependência de banco.
- Cada mídia recebe um UUID no domínio; esse identificador é aceito opcionalmente para reidratação.

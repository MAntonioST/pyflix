# PyFlix

> Plataforma de streaming simulada para estudar Python moderno, arquitetura limpa e engenharia de software em um projeto evolutivo.

## Sobre o projeto

O PyFlix é um projeto de aprendizado e portfólio que modela partes de uma plataforma de streaming: catálogo de filmes e séries, episódios, usuários e perfis. O foco é praticar separação de responsabilidades, regras de domínio explícitas, persistência relacional e testes automatizados.

## Estado atual

O domínio, os casos de uso do catálogo, os DTOs, os contratos de repositório, o adaptador SQLAlchemy, a unidade de trabalho, as configurações e a migração inicial do banco estão implementados. A API HTTP com FastAPI ainda não foi implementada; a pasta de interface está reservada para essa evolução.

## Arquitetura

O projeto segue **Clean Architecture** e **Ports & Adapters (Arquitetura Hexagonal)**. Em termos simples, as regras centrais não dependem do banco nem de frameworks: a aplicação conversa com contratos, e os adaptadores de infraestrutura implementam esses contratos.

```mermaid
flowchart TB
    subgraph entrada["Entrada — interface HTTP (futura)" ]
        cliente["Cliente / consumidor"]
        api["API FastAPI<br/>(a implementar)"]
        cliente --> api
    end

    subgraph aplicacao["Aplicação" ]
        casos["Casos de uso<br/>Salvar · Buscar · Listar · Remover"]
        registro["RegistroDeMappers"]
        filmeStrategy["FilmeDTOMapper<br/>(Strategy)"]
        serieStrategy["SerieDTOMapper<br/>(Strategy)"]
        catalogoPort["Porta de catálogo<br/>CatalogoRepository"]
        uowPort["Porta transacional<br/>UnitOfWork"]
        casos --> registro
        registro --> filmeStrategy
        registro --> serieStrategy
        casos --> catalogoPort
        casos --> uowPort
    end

    subgraph dominio["Domínio" ]
        entidades["Filme · Serie · Episodio<br/>Usuario · Perfil"]
        valores["Value Objects<br/>Duração · Classificação · Avaliação · Email"]
        contratos["Contratos focados<br/>LeitorDeCatalogo · GravadorDeCatalogo"]
        entidades --- valores
    end

    subgraph infraestrutura["Infraestrutura — persistência real" ]
        repositorio["SqlAlchemyCatalogoRepository<br/>+ Data Mappers"]
        uow["SqlAlchemyUnitOfWork"]
        orm["SQLAlchemy ORM<br/>filmes · series · episodios"]
        banco[("SQLite — pyflix.db")]
        alembic["Alembic<br/>migrações"]
        repositorio --> orm
        uow --> repositorio
        orm --> banco
        alembic --> banco
    end

    api -.->|"entrada planejada"| casos
    filmeStrategy --> entidades
    serieStrategy --> entidades
    repositorio -.->|"implementa"| catalogoPort
    repositorio -.->|"implementa"| contratos
    uow -.->|"implementa"| uowPort
    repositorio --> entidades
```

A linha tracejada entre a API e os casos de uso marca a entrada HTTP planejada; as linhas tracejadas com “implementa” mostram os adaptadores que cumprem os contratos. As demais setas representam dependências ou integrações existentes. **A direção das dependências aponta para o núcleo:** a aplicação depende do domínio e de portas; a infraestrutura depende dessas portas para implementá-las, nunca o contrário.

### O que cada camada faz

- **Domínio:** entidades, objetos-valor, invariantes e contratos focados de leitura e escrita do catálogo. Não conhece FastAPI nem SQLAlchemy.
- **Aplicação:** casos de uso, DTOs e portas para persistência e transações. Coordena o trabalho sem criar componentes de banco diretamente.
- **Infraestrutura:** implementa a persistência com SQLAlchemy, converte entre entidades e modelos ORM e controla transações com a unidade de trabalho.
- **Interface:** será a fronteira HTTP. A API FastAPI ainda não faz parte da implementação atual.

### Padrões e decisões de domínio

- **Strategy:** `FilmeDTOMapper` e `SerieDTOMapper` convertem entradas e entidades para os DTOs de cada tipo. `RegistroDeMappers` escolhe a estratégia por tipo concreto.
- **Repository e Ports & Adapters:** os casos de uso dependem de contratos; `SqlAlchemyCatalogoRepository` fornece a implementação relacional.
- **Unit of Work:** agrupa as operações em uma transação; alterações não confirmadas são revertidas ao sair do escopo.
- **Aggregate Root:** `Serie` controla seus episódios. `Episodio` pertence à série e não é uma raiz independente do catálogo.
- **Sem herança comum entre tipos de catálogo:** `Filme` e `Serie` são entidades independentes; o tipo comum de catálogo é uma união de tipos.
- **Persistência relacional:** filmes, séries e episódios usam tabelas próprias. Episódios têm vínculo com a série, exclusão em cascata e unicidade por série, temporada e número.

## Tecnologias

| Tecnologia | Uso no projeto |
|---|---|
| Python 3.12+ | Linguagem e tipagem estática |
| SQLAlchemy 2.x | Mapeamento ORM e acesso ao banco relacional |
| SQLite | Banco padrão de desenvolvimento (`sqlite:///./pyflix.db`) |
| Alembic | Migrações de esquema |
| pydantic-settings | Configurações carregadas do ambiente e de `.env` |
| pytest e pytest-cov | Testes e medição de cobertura; o projeto configura mínimo de 90% |
| mypy e Ruff | Verificação de tipos, lint e formatação |
| FastAPI e Pydantic v2 | Dependências declaradas para a futura API; a interface HTTP ainda não está implementada |

## Estrutura do projeto

```text
src/pyflix/
├── application/
│   ├── dtos/                 # DTOs e estratégias de conversão
│   ├── use_cases/            # Salvar, buscar, listar e remover do catálogo
│   └── ports.py              # Contratos de catálogo e Unit of Work
├── domain/
│   ├── entities/             # Filme, Serie, Episodio, Usuario e Perfil
│   ├── repositories/         # Contratos focados de leitura e escrita
│   └── value_objects/        # Duração, classificação, avaliação e email
├── infrastructure/
│   ├── database/             # Modelos ORM, sessão e Data Mappers
│   ├── repositories/         # Repositório SQLAlchemy
│   └── sqlalchemy_unit_of_work.py
├── interface/api/v1/         # Fronteira HTTP reservada para evolução
└── config.py                 # Configurações da aplicação

migrations/                   # Ambiente e versão inicial do Alembic
tests/
├── unit/                     # Testes unitários
├── contract/                 # Contratos comuns dos repositórios
└── integration/              # Banco, ORM, migrações e persistência
```

## Requisitos e instalação

Requisitos: Python 3.12 ou superior e `uv` (recomendado) ou `pip`.

Com `uv`:

```bash
uv sync --extra dev
```

Com `pip`:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -e '.[dev]'
```

## Banco de dados e configurações

A configuração padrão usa SQLite no arquivo local `pyflix.db`. As opções são lidas de variáveis de ambiente ou de um arquivo `.env`; por exemplo, `DATABASE_URL` define a URL de conexão e `SQL_ECHO` ativa ou desativa o log das consultas SQL.

Para aplicar as migrações do banco padrão:

```bash
alembic upgrade head
```

## Testes e qualidade

Execute na raiz do projeto, com o ambiente virtual ativado:

```bash
python -m pytest --cov=pyflix --cov-report=term-missing
python -m mypy
python -m ruff check .
python -m ruff format --check .
```

A configuração do projeto exige cobertura mínima de **90%**. Os testes estão separados em unitários, de contrato e de integração.

## Autor

**Marco Antonio Teixeira** — Engenheiro de Software, estudando **IA para Devs na FIAP**.

[LinkedIn](https://www.linkedin.com/in/marco-antonio-teixeira-5890084a/)

## Licença

Este projeto está licenciado sob a **MIT License**. Consulte o arquivo `LICENSE` para ver o texto integral.

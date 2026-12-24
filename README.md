# PyFlix

> Plataforma de streaming simulada para estudar Python moderno, arquitetura limpa e engenharia de software em um projeto evolutivo.

## Sobre o projeto

O PyFlix é um projeto de aprendizado e portfólio que modela partes de uma plataforma de streaming: catálogo de filmes e séries, episódios, usuários e perfis. O foco é praticar separação de responsabilidades, regras de domínio explícitas, persistência relacional e testes automatizados.

## Estado atual

O backend principal oferece API HTTP com FastAPI para cadastrar, consultar, listar e remover filmes e séries. A persistência usa SQLAlchemy e SQLite, com migrações Alembic. `bff/` contém o Backend for Frontend, que intermedeia as chamadas da interface e compõe uma visão resumida do catálogo; `frontend/` contém a aplicação Angular de apresentação.

A interface Angular não implementa regras de negócio: apresenta os dados e encaminha as intenções do usuário ao BFF. O BFF agrega dados para a tela e encaminha operações à API principal, responsável pelos casos de uso e pelo domínio.

## Arquitetura

O projeto segue **Clean Architecture** e **Ports & Adapters (Arquitetura Hexagonal)** no backend. O Angular atua como camada de apresentação, e o BFF isola o contrato específico da interface do contrato da API principal.

```mermaid
flowchart LR
    pessoa["Pessoa usuária"] --> navegador["Navegador"]
    navegador --> angular["Angular<br/>apresentação e encaminhamento de interações"]
    angular -->|"HTTP /api/v1"| bff["BFF — FastAPI<br/>agregação e adaptação para a UI"]
    bff -->|"HTTP /api/v1"| api["API principal — FastAPI"]

    subgraph nucleo["Backend principal — dependências apontam para dentro"]
        api --> casos["Aplicação<br/>casos de uso e DTOs"]
        casos --> portas["Portas<br/>catálogo e transação"]
        casos --> dominio["Domínio<br/>entidades e regras"]
        adaptadores["Infraestrutura<br/>repositório SQLAlchemy e Unit of Work"] --> portas
        adaptadores --> banco[("SQLite")]
        migracoes["Alembic"] --> banco
    end
```

### Responsabilidade de cada parte

- **Angular:** exibe catálogo, formulários e estados visuais. Os eventos da tela apenas chamam o BFF; não contêm regras de domínio nem acessam diretamente o banco ou a API principal.
- **BFF:** oferece um contrato apropriado à interface, encaminha operações do catálogo ao backend principal e compõe a resposta de resumo em `GET /api/v1/home`.
- **API principal:** expõe a API REST de catálogo e converte requisições HTTP em chamadas aos casos de uso.
- **Aplicação:** coordena casos de uso, DTOs e portas sem depender da interface web ou do banco concreto.
- **Domínio:** contém entidades, objetos-valor, invariantes e contratos. Não conhece FastAPI nem SQLAlchemy.
- **Infraestrutura:** implementa persistência com SQLAlchemy, converte entre entidades e modelos ORM e controla transações com Unit of Work.

### Padrões e decisões de domínio

- **Strategy:** `FilmeDTOMapper` e `SerieDTOMapper` convertem dados e entidades para os DTOs de cada tipo. `RegistroDeMappers` escolhe a estratégia por tipo concreto.
- **Repository e Ports & Adapters:** os casos de uso dependem de contratos; `SqlAlchemyCatalogoRepository` fornece a implementação relacional.
- **Unit of Work:** agrupa operações em uma transação; alterações não confirmadas são revertidas ao sair do escopo.
- **Aggregate Root:** `Serie` controla seus episódios. `Episodio` pertence à série e não é uma raiz independente do catálogo.
- **Sem herança comum entre tipos de catálogo:** `Filme` e `Serie` são entidades independentes; o tipo comum de catálogo é uma união de tipos.
- **Persistência relacional:** filmes, séries e episódios usam tabelas próprias. Episódios têm vínculo com a série, exclusão em cascata e unicidade por série, temporada e número.

## Tecnologias

| Tecnologia | Uso |
|---|---|
| Python 3.12+ | Backend, BFF e tipagem estática |
| FastAPI + Pydantic v2 | API principal e BFF |
| SQLAlchemy 2.x + SQLite | Persistência relacional local |
| Alembic | Migrações de esquema |
| Angular 22 + TypeScript | Interface web de apresentação |
| HTTPX | Comunicação do BFF com a API principal |
| pytest, pytest-cov, mypy e Ruff | Testes, cobertura, tipos, lint e formatação |

## Estrutura do projeto

```text
src/pyflix/                    # API principal e backend
├── application/                # DTOs, portas e casos de uso
├── domain/                     # Entidades, regras e objetos-valor
├── infrastructure/             # SQLAlchemy, repositórios e Unit of Work
├── interface/api/v1/            # Endpoints e schemas HTTP do backend
└── main.py                      # Composição da API principal

bff/
├── src/pyflix_bff/              # BFF FastAPI: proxy e composição da UI
└── tests/                       # Testes do BFF

frontend/                        # Aplicação Angular
└── src/app/                     # Componentes de apresentação e cliente HTTP

migrations/                      # Migrações Alembic do backend principal
tests/                           # Testes unitários, de contrato e integração
```

## Requisitos e instalação

Requisitos: Python 3.12 ou superior, Node.js compatível com Angular 22 e npm.

### Backend principal

Na raiz do repositório, crie e ative um ambiente virtual e instale as dependências:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m alembic upgrade head
python -m uvicorn pyflix.main:app --reload --port 8000
```

A API principal estará em `http://127.0.0.1:8000`; a documentação Swagger fica em `/docs` e a verificação simples de processo em `/health`.

### BFF

Em outro terminal, na raiz do repositório e com o mesmo ambiente virtual ativo:

```bash
python -m pip install -e './bff'
python -m uvicorn pyflix_bff.main:app --reload --port 8001
```

Por padrão, o BFF chama a API principal em `http://127.0.0.1:8000/api/v1`. Para apontar para outro endereço, defina `PYFLIX_API_URL` antes de iniciá-lo, por exemplo `PYFLIX_API_URL=http://127.0.0.1:8000/api/v1`.

### Angular

Em um terceiro terminal:

```bash
cd frontend
npm install
npm start
```

Abra `http://localhost:4200`. O proxy de desenvolvimento do Angular encaminha `/api` ao BFF em `http://127.0.0.1:8001`, então o navegador não chama a API principal diretamente.

## Endpoints

### API principal — porta 8000

| Método | Endpoint | Descrição |
|---|---|---|
| `POST` | `/api/v1/catalogo/filmes` | Cadastra um filme |
| `POST` | `/api/v1/catalogo/series` | Cadastra uma série e seus episódios |
| `GET` | `/api/v1/catalogo` | Lista filmes e séries |
| `GET` | `/api/v1/catalogo/{identificador}` | Busca um item pelo UUID |
| `DELETE` | `/api/v1/catalogo/{identificador}` | Remove um item |

### BFF — porta 8001

O BFF publica as mesmas operações de catálogo sob `/api/v1/catalogo` e também `GET /api/v1/home`, que retorna os itens e as contagens por tipo para a tela inicial. A interface Angular usa somente o BFF.

## Banco de dados e configurações

A configuração padrão usa SQLite no arquivo local `pyflix.db`. As opções do backend são lidas de variáveis de ambiente ou de `.env`; `DATABASE_URL` define a URL de conexão e `SQL_ECHO` ativa ou desativa o log das consultas SQL. O endereço da API principal usado pelo BFF pode ser definido com `PYFLIX_API_URL`.

Para aplicar ou atualizar as migrações do banco:

```bash
python -m alembic upgrade head
```

## Testes e qualidade

Execute na raiz do projeto, com o ambiente virtual ativado:

```bash
python -m pytest --cov=pyflix --cov-report=term-missing
python -m mypy
python -m ruff check .
python -m ruff format --check .
```

Os testes do BFF podem ser executados separadamente após instalar as dependências de desenvolvimento declaradas em `bff/pyproject.toml`:

```bash
python -m pip install -e './bff[dev]'
python -m pytest bff/tests -q
```

A configuração do backend principal exige cobertura mínima de **90%**. Os testes estão separados em unitários, de contrato e de integração.

## Autor

**Marco Antonio Teixeira** — Engenheiro de Software, estudando **IA para Devs na FIAP**.

[LinkedIn](https://www.linkedin.com/in/marco-antonio-teixeira-5890084a/)

## Licença

Este projeto está licenciado sob a **MIT License**. Consulte o arquivo `LICENSE` para ver o texto integral.

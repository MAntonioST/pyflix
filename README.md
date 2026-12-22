# PyFlix

Plataforma de streaming simulada, desenvolvida como projeto de aprendizado em Python 3.12+.
Nesta primeira fase, o foco é o domínio: regras de negócio puras e independentes de frameworks,
bancos de dados ou transporte HTTP.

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

A estrutura já reserva espaço para as fases seguintes; nesta fase só o domínio e os testes unitários
são implementados. A regra de comentário linha a linha está aplicada ao código Python para apoiar o
estudo de sintaxe, tipagem, imutabilidade e princípios de design.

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

A suíte exige pelo menos 90% de cobertura; o relatório atual da Fase 1 supera esse limiar.
Executar `pytest` simples valida todos os testes sem calcular cobertura.

## Fase 1 — Domínio

Value objects imutáveis e autovalidados: `Email`, `Duracao`, `Avaliacao` e
`ClassificacaoIndicativa`. Entidades: `Filme`, `Episodio`, `Serie` (raiz de agregado), `Usuario` e
`Perfil`; `Midia` define um contrato abstrato para substituição polimórfica. O perfil infantil só
permite conteúdo classificado como Livre ou 10 anos, e cada usuário pode manter até cinco perfis.

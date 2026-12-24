"""Dependências HTTP para acesso aos serviços da aplicação."""

from fastapi import Request

from pyflix.infrastructure.sqlalchemy_unit_of_work import SqlAlchemyUnitOfWork


def get_unit_of_work(request: Request) -> SqlAlchemyUnitOfWork:
    """Cria uma unidade de trabalho vinculada ao banco desta aplicação."""
    return SqlAlchemyUnitOfWork(request.app.state.session_factory)

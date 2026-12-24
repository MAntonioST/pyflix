"""Repositórios concretos para os adaptadores do PyFlix."""

from pyflix.infrastructure.repositories.catalogo_em_memoria import CatalogoEmMemoria
from pyflix.infrastructure.repositories.sqlalchemy_catalogo_repository import SqlAlchemyCatalogoRepository

__all__ = ["CatalogoEmMemoria", "SqlAlchemyCatalogoRepository"]

"""Unidade de trabalho transacional para persistência SQLAlchemy."""

from types import TracebackType
from typing import Self

from sqlalchemy.orm import Session, sessionmaker

from pyflix.application.ports import CatalogoRepository
from pyflix.infrastructure.database.data_mappers import RegistroDeDataMappers
from pyflix.infrastructure.repositories.sqlalchemy_catalogo_repository import SqlAlchemyCatalogoRepository


class SqlAlchemyUnitOfWork:
    """Agrupa as operações do catálogo em uma transação de banco de dados."""

    catalogo: CatalogoRepository

    def __init__(
        self,
        session_factory: sessionmaker[Session],
        mappers: RegistroDeDataMappers | None = None,
    ) -> None:
        self._session_factory = session_factory
        self._mappers = mappers if mappers is not None else RegistroDeDataMappers()
        self._session: Session | None = None
        self._committed = False

    def __enter__(self) -> Self:
        """Abre uma sessão e disponibiliza o repositório na transação."""
        if self._session is not None:
            raise RuntimeError("A unidade de trabalho já possui uma transação ativa.")
        self._session = self._session_factory()
        self.catalogo = SqlAlchemyCatalogoRepository(self._session, self._mappers)
        self._committed = False
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Desfaz alterações não confirmadas e sempre fecha a sessão."""
        session = self._session
        if session is None:
            return
        try:
            if exc_type is not None or not self._committed:
                session.rollback()
        finally:
            session.close()
            self._session = None
            self._committed = False

    def commit(self) -> None:
        """Confirma a transação ativa ou informa que não há transação."""
        if self._session is None:
            raise RuntimeError("Não há transação ativa para confirmar.")
        self._session.commit()
        self._committed = True

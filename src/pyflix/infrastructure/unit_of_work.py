"""Unidade de trabalho em memória para testes e execução local."""

from copy import deepcopy
from types import TracebackType
from typing import Self
from uuid import UUID

from pyflix.domain.entities.item_catalogo import ItemCatalogo
from pyflix.infrastructure.repositories.catalogo_em_memoria import CatalogoEmMemoria


class InMemoryUnitOfWork:
    """Agrupa operações em memória e reverte alterações não confirmadas."""

    def __init__(self) -> None:
        self._itens: dict[UUID, ItemCatalogo] = {}
        self.catalogo = CatalogoEmMemoria(self._itens)
        self._snapshot: dict[UUID, ItemCatalogo] | None = None
        self._committed = False

    def __enter__(self) -> Self:
        """Inicia uma transação e guarda uma cópia do estado atual."""
        if self._snapshot is not None:
            raise RuntimeError("A unidade de trabalho já possui uma transação ativa.")
        self._snapshot = deepcopy(self._itens)
        self._committed = False
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Reverte transações com erro ou sem commit explícito."""
        if self._snapshot is None:
            return
        if exc_type is not None or not self._committed:
            self._itens.clear()
            self._itens.update(self._snapshot)
        self._snapshot = None
        self._committed = False

    def commit(self) -> None:
        """Marca a transação atual como confirmada."""
        if self._snapshot is None:
            raise RuntimeError("Não há transação ativa para confirmar.")
        self._committed = True

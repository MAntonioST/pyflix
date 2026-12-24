"""Portas da aplicação para catálogo e controle transacional."""

from types import TracebackType
from typing import Protocol, Self
from uuid import UUID

from pyflix.domain.entities.item_catalogo import ItemCatalogo


class CatalogoRepository(Protocol):
    """Contrato de persistência das raízes do catálogo."""

    def buscar_por_id(self, identificador: UUID) -> ItemCatalogo | None:
        """Busca item pela identidade ou retorna None."""
        ...

    def listar(self) -> list[ItemCatalogo]:
        """Lista as raízes do catálogo."""
        ...

    def salvar(self, item: ItemCatalogo) -> None:
        """Insere ou atualiza uma raiz do catálogo."""
        ...

    def remover(self, identificador: UUID) -> bool:
        """Remove item pela identidade e informa se ele existia."""
        ...


class UnitOfWork(Protocol):
    """Contrato para agrupar operações de catálogo em uma transação."""

    catalogo: CatalogoRepository

    def __enter__(self) -> Self:
        """Inicia a transação e retorna esta unidade de trabalho."""
        ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Finaliza a transação e desfaz alterações não confirmadas."""
        ...

    def commit(self) -> None:
        """Confirma as alterações realizadas na transação."""
        ...

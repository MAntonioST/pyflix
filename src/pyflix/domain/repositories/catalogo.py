"""Portas de leitura e escrita para as raízes do catálogo."""

from typing import Protocol
from uuid import UUID

from pyflix.domain.entities.item_catalogo import ItemCatalogo


class LeitorDeCatalogo(Protocol):
    """Contrato de leitura do catálogo."""

    def buscar_por_id(self, identificador: UUID) -> ItemCatalogo | None:
        """Busca item pela identidade ou retorna None."""
        ...

    def listar(self) -> list[ItemCatalogo]:
        """Lista as raízes presentes no catálogo."""
        ...


class GravadorDeCatalogo(Protocol):
    """Contrato de escrita do catálogo."""

    def salvar(self, item: ItemCatalogo) -> None:
        """Insere ou atualiza uma raiz do catálogo."""
        ...

    def remover(self, identificador: UUID) -> bool:
        """Remove item pela identidade e informa se ele existia."""
        ...

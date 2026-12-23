"""Adaptador de catálogo em memória com isolamento por cópia profunda."""

from copy import deepcopy
from uuid import UUID

from pyflix.domain.entities.item_catalogo import ItemCatalogo


class CatalogoEmMemoria:
    """Armazena cópias das raízes para isolar o estado persistido."""

    def __init__(self, itens: dict[UUID, ItemCatalogo] | None = None) -> None:
        self._itens = itens if itens is not None else {}

    def buscar_por_id(self, identificador: UUID) -> ItemCatalogo | None:
        """Retorna uma cópia do item encontrado ou None."""
        item = self._itens.get(identificador)
        return deepcopy(item) if item is not None else None

    def listar(self) -> list[ItemCatalogo]:
        """Retorna cópias das raízes na ordem de inserção."""
        return deepcopy(list(self._itens.values()))

    def salvar(self, item: ItemCatalogo) -> None:
        """Armazena uma cópia do item pela sua identidade."""
        self._itens[item.identificador] = deepcopy(item)

    def remover(self, identificador: UUID) -> bool:
        """Remove item e retorna se havia registro com a identidade informada."""
        removido = self._itens.pop(identificador, None)
        return removido is not None

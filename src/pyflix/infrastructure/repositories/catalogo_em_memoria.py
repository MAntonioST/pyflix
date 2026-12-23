"""Adaptador de catálogo em memória."""

from uuid import UUID

from pyflix.domain.entities.item_catalogo import ItemCatalogo


class CatalogoEmMemoria:
    """Armazena raízes de catálogo em um dicionário local."""

    def __init__(self) -> None:
        self._itens: dict[UUID, ItemCatalogo] = {}

    def buscar_por_id(self, identificador: UUID) -> ItemCatalogo | None:
        """Retorna o item encontrado ou None."""
        return self._itens.get(identificador)

    def listar(self) -> list[ItemCatalogo]:
        """Retorna uma lista nova com a ordem de inserção preservada."""
        return list(self._itens.values())

    def salvar(self, item: ItemCatalogo) -> None:
        """Insere ou substitui item com a mesma identidade."""
        self._itens[item.identificador] = item

    def remover(self, identificador: UUID) -> bool:
        """Remove item e retorna se havia registro com a identidade informada."""
        removido = self._itens.pop(identificador, None)
        return removido is not None

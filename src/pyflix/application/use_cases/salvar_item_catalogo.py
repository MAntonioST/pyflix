"""Caso de uso para salvar item de catálogo."""

from pyflix.application.dtos.catalogo import SalvarItemCatalogoInput, SalvarItemCatalogoOutput
from pyflix.application.ports import UnitOfWork


class SalvarItemCatalogo:
    """Salva uma raiz do catálogo em uma unidade de trabalho."""

    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    def executar(self, entrada: SalvarItemCatalogoInput) -> SalvarItemCatalogoOutput:
        """Salva o item e retorna sua identidade."""
        with self._uow as uow:
            uow.catalogo.salvar(entrada.item)
            uow.commit()
        return SalvarItemCatalogoOutput(identificador=entrada.item.identificador)

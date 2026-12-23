"""Caso de uso para remover item de catálogo."""

from pyflix.application.dtos.catalogo import RemoverItemCatalogoInput, RemoverItemCatalogoOutput
from pyflix.application.ports import UnitOfWork


class RemoverItemCatalogo:
    """Remove item e confirma a operação dentro de uma unidade de trabalho."""

    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    def executar(self, entrada: RemoverItemCatalogoInput) -> RemoverItemCatalogoOutput:
        """Remove pelo UUID e informa se o item existia."""
        with self._uow as uow:
            removido = uow.catalogo.remover(entrada.identificador)
            uow.commit()
        return RemoverItemCatalogoOutput(removido=removido)

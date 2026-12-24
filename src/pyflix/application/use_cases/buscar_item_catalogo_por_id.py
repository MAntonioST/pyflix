"""Caso de uso de busca de item de catálogo por identidade."""

from pyflix.application.dtos.catalogo import (
    BuscarItemCatalogoInput,
    BuscarItemCatalogoOutput,
    RegistroDeMappers,
)
from pyflix.application.ports import UnitOfWork


class BuscarItemCatalogoPorId:
    """Busca item e delega sua conversão ao registro de estratégias."""

    def __init__(
        self,
        uow: UnitOfWork,
        mappers: RegistroDeMappers | None = None,
    ) -> None:
        self._uow = uow
        self._mappers = mappers if mappers is not None else RegistroDeMappers()

    def executar(self, entrada: BuscarItemCatalogoInput) -> BuscarItemCatalogoOutput:
        """Busca item pelo UUID e mapeia somente quando existe."""
        with self._uow as uow:
            item = uow.catalogo.buscar_por_id(entrada.identificador)
            dto = self._mappers.mapear(item) if item is not None else None
            uow.commit()
        return BuscarItemCatalogoOutput(item=dto)

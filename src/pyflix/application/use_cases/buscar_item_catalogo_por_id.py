"""Caso de uso de busca de item de catálogo por identidade."""

from pyflix.application.dtos.catalogo import (
    BuscarItemCatalogoInput,
    BuscarItemCatalogoOutput,
    RegistroDeMappers,
)
from pyflix.domain.repositories.catalogo import LeitorDeCatalogo


class BuscarItemCatalogoPorId:
    """Busca item e delega sua conversão ao registro de estratégias."""

    def __init__(
        self,
        leitor: LeitorDeCatalogo,
        mappers: RegistroDeMappers | None = None,
    ) -> None:
        self._leitor = leitor
        self._mappers = mappers if mappers is not None else RegistroDeMappers()

    def executar(self, entrada: BuscarItemCatalogoInput) -> BuscarItemCatalogoOutput:
        """Busca item pelo UUID e mapeia somente quando existe."""
        item = self._leitor.buscar_por_id(entrada.identificador)
        dto = self._mappers.mapear(item) if item is not None else None
        return BuscarItemCatalogoOutput(item=dto)

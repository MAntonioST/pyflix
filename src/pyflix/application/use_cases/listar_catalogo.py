"""Caso de uso para listar as raízes do catálogo."""

from pyflix.application.dtos.catalogo import ListarCatalogoOutput, RegistroDeMappers
from pyflix.domain.repositories.catalogo import LeitorDeCatalogo


class ListarCatalogo:
    """Lista entidades e converte cada uma usando o mapper registrado por tipo."""

    def __init__(self, leitor: LeitorDeCatalogo, mappers: RegistroDeMappers | None = None) -> None:
        self._leitor = leitor
        self._mappers = mappers if mappers is not None else RegistroDeMappers()

    def executar(self) -> ListarCatalogoOutput:
        """Retorna DTOs em ordem de listagem do repositório."""
        itens = tuple(self._mappers.mapear(item) for item in self._leitor.listar())
        return ListarCatalogoOutput(itens=itens)

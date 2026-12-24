"""Caso de uso para listar as raízes do catálogo."""

from pyflix.application.dtos.catalogo import ListarCatalogoOutput, RegistroDeMappers
from pyflix.application.ports import UnitOfWork


class ListarCatalogo:
    """Lista entidades e converte cada uma usando o mapper registrado por tipo."""

    def __init__(self, uow: UnitOfWork, mappers: RegistroDeMappers | None = None) -> None:
        self._uow = uow
        self._mappers = mappers if mappers is not None else RegistroDeMappers()

    def executar(self) -> ListarCatalogoOutput:
        """Retorna DTOs em ordem de listagem do repositório."""
        with self._uow as uow:
            itens = tuple(self._mappers.mapear(item) for item in uow.catalogo.listar())
            uow.commit()
        return ListarCatalogoOutput(itens=itens)

"""Caso de uso para salvar uma raiz do catálogo a partir de dados primitivos."""

from pyflix.application.dtos.catalogo import (
    RegistroDeMappers,
    SalvarItemCatalogoInput,
    SalvarItemCatalogoOutput,
)
from pyflix.application.ports import UnitOfWork


class SalvarItemCatalogo:
    """Converte a entrada, persiste a raiz e confirma a unidade de trabalho."""

    def __init__(self, uow: UnitOfWork, mappers: RegistroDeMappers | None = None) -> None:
        self._uow = uow
        self._mappers = mappers if mappers is not None else RegistroDeMappers()

    def executar(self, entrada: SalvarItemCatalogoInput) -> SalvarItemCatalogoOutput:
        """Cria a entidade com a estratégia registrada e retorna sua identidade."""
        item = self._mappers.criar_entidade(entrada)
        with self._uow as uow:
            uow.catalogo.salvar(item)
            uow.commit()
        return SalvarItemCatalogoOutput(identificador=item.identificador)

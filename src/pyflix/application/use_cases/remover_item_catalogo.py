"""Caso de uso para remover item de catálogo."""

from pyflix.application.dtos.catalogo import RemoverItemCatalogoInput, RemoverItemCatalogoOutput
from pyflix.domain.repositories.catalogo import GravadorDeCatalogo


class RemoverItemCatalogo:
    """Solicita remoção e traduz o resultado para a saída da aplicação."""

    def __init__(self, gravador: GravadorDeCatalogo) -> None:
        self._gravador = gravador

    def executar(self, entrada: RemoverItemCatalogoInput) -> RemoverItemCatalogoOutput:
        """Remove pelo UUID e informa se o item existia."""
        removido = self._gravador.remover(entrada.identificador)
        return RemoverItemCatalogoOutput(removido=removido)

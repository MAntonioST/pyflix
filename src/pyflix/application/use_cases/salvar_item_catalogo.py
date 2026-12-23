"""Caso de uso para salvar item de catálogo."""

from pyflix.application.dtos.catalogo import SalvarItemCatalogoInput, SalvarItemCatalogoOutput
from pyflix.domain.repositories.catalogo import GravadorDeCatalogo


class SalvarItemCatalogo:
    """Solicita ao port de escrita a gravação de uma raiz de catálogo."""

    def __init__(self, gravador: GravadorDeCatalogo) -> None:
        self._gravador = gravador

    def executar(self, entrada: SalvarItemCatalogoInput) -> SalvarItemCatalogoOutput:
        """Salva o item e retorna a identidade atribuída pelo domínio."""
        self._gravador.salvar(entrada.item)
        return SalvarItemCatalogoOutput(identificador=entrada.item.identificador)

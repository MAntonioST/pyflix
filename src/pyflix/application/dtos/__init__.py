"""DTOs públicos da camada de aplicação."""

from pyflix.application.dtos.catalogo import (
    BuscarMidiaInput,
    BuscarMidiaOutput,
    ListarCatalogoOutput,
    MidiaDTO,
    RemoverMidiaInput,
    RemoverMidiaOutput,
    SalvarMidiaInput,
    SalvarMidiaOutput,
)

__all__ = [  # Exportação explícita documenta a API pública deste pacote.
    "BuscarMidiaInput",
    "BuscarMidiaOutput",
    "ListarCatalogoOutput",
    "MidiaDTO",
    "RemoverMidiaInput",
    "RemoverMidiaOutput",
    "SalvarMidiaInput",
    "SalvarMidiaOutput",
]

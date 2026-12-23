"""DTOs e mapeadores públicos da aplicação."""

from pyflix.application.dtos.catalogo import (
    BuscarItemCatalogoInput,
    BuscarItemCatalogoOutput,
    EpisodioDTO,
    FilmeDTO,
    FilmeDTOMapper,
    ItemCatalogoDTO,
    ListarCatalogoOutput,
    RegistroDeMappers,
    RemoverItemCatalogoInput,
    RemoverItemCatalogoOutput,
    SalvarItemCatalogoInput,
    SalvarItemCatalogoOutput,
    SerieDTO,
    SerieDTOMapper,
)

__all__ = [
    "BuscarItemCatalogoInput",
    "BuscarItemCatalogoOutput",
    "EpisodioDTO",
    "FilmeDTO",
    "FilmeDTOMapper",
    "ItemCatalogoDTO",
    "ListarCatalogoOutput",
    "RegistroDeMappers",
    "RemoverItemCatalogoInput",
    "RemoverItemCatalogoOutput",
    "SalvarItemCatalogoInput",
    "SalvarItemCatalogoOutput",
    "SerieDTO",
    "SerieDTOMapper",
]

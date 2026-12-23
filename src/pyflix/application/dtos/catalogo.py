"""DTOs de entrada e saída dos casos de uso do catálogo."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol
from uuid import UUID

from pyflix.domain.entities.filme import Filme
from pyflix.domain.entities.item_catalogo import ItemCatalogo
from pyflix.domain.entities.serie import Serie
from pyflix.domain.entities.tipo_midia import TipoMidia
from pyflix.domain.exceptions import TipoNaoSuportadoError


@dataclass(frozen=True, slots=True)
class BuscarItemCatalogoInput:
    """Entrada para buscar um item pela identidade."""

    identificador: UUID


@dataclass(frozen=True, slots=True)
class SalvarItemCatalogoInput:
    """Entrada para salvar uma raiz validada do catálogo."""

    item: ItemCatalogo


@dataclass(frozen=True, slots=True)
class RemoverItemCatalogoInput:
    """Entrada para remover um item pela identidade."""

    identificador: UUID


@dataclass(frozen=True, slots=True)
class EpisodioDTO:
    """Representação imutável de um episódio da série."""

    identificador: UUID
    titulo: str
    temporada: int
    numero: int
    duracao_minutos: int
    classificacao_idade_minima: int


@dataclass(frozen=True, slots=True)
class FilmeDTO:
    """Representação imutável de um filme."""

    identificador: UUID
    titulo: str
    tipo: TipoMidia
    classificacao_idade_minima: int
    duracao_minutos: int
    avaliacao: Decimal | None


@dataclass(frozen=True, slots=True)
class SerieDTO:
    """Representação imutável de uma série e seus episódios."""

    identificador: UUID
    titulo: str
    tipo: TipoMidia
    classificacao_idade_minima: int
    episodios: tuple[EpisodioDTO, ...]
    duracao_total_minutos: int


type ItemCatalogoDTO = FilmeDTO | SerieDTO


class MapperDeItemCatalogo(Protocol):
    """Contrato de conversão de uma entidade do catálogo para DTO."""

    def mapear(self, item: ItemCatalogo) -> ItemCatalogoDTO:
        """Converte a entidade recebida para sua representação de saída."""
        ...


class FilmeDTOMapper:
    """Mapeia Filme para FilmeDTO."""

    def mapear(self, item: ItemCatalogo) -> FilmeDTO:
        """Converte os atributos de domínio do filme para tipos de transporte."""
        if type(item) is not Filme:
            raise TipoNaoSuportadoError(f"FilmeDTOMapper não aceita {type(item).__name__}.")
        return FilmeDTO(
            identificador=item.identificador,
            titulo=item.titulo,
            tipo=item.tipo,
            classificacao_idade_minima=item.classificacao.idade_minima.value,
            duracao_minutos=item.duracao.minutos,
            avaliacao=item.avaliacao.valor if item.avaliacao is not None else None,
        )


class SerieDTOMapper:
    """Mapeia Serie para SerieDTO, incluindo seus episódios."""

    def mapear(self, item: ItemCatalogo) -> SerieDTO:
        """Converte a série e os episódios ordenados para DTOs imutáveis."""
        if type(item) is not Serie:
            raise TipoNaoSuportadoError(f"SerieDTOMapper não aceita {type(item).__name__}.")
        episodios = tuple(
            EpisodioDTO(
                identificador=episodio.identificador,
                titulo=episodio.titulo,
                temporada=episodio.temporada,
                numero=episodio.numero,
                duracao_minutos=episodio.duracao.minutos,
                classificacao_idade_minima=episodio.classificacao.idade_minima.value,
            )
            for episodio in item.episodios
        )
        return SerieDTO(
            identificador=item.identificador,
            titulo=item.titulo,
            tipo=item.tipo,
            classificacao_idade_minima=item.classificacao.idade_minima.value,
            episodios=episodios,
            duracao_total_minutos=item.duracao_total_minutos,
        )


class RegistroDeMappers:
    """Registro explícito de estratégias de conversão por tipo concreto."""

    def __init__(
        self,
        mappers: dict[type[object], MapperDeItemCatalogo] | None = None,
    ) -> None:
        self._mappers: dict[type[object], MapperDeItemCatalogo] = {
            Filme: FilmeDTOMapper(),
            Serie: SerieDTOMapper(),
        }
        if mappers is not None:
            self._mappers = mappers

    def mapear(self, item: ItemCatalogo) -> ItemCatalogoDTO:
        """Seleciona mapper pelo tipo concreto ou informa que não há suporte."""
        mapper = self._mappers.get(type(item))
        if mapper is None:
            raise TipoNaoSuportadoError(f"Tipo de catálogo não registrado: {type(item).__name__}.")
        return mapper.mapear(item)


@dataclass(frozen=True, slots=True)
class BuscarItemCatalogoOutput:
    """Saída de busca, com ausência representada por None."""

    item: ItemCatalogoDTO | None


@dataclass(frozen=True, slots=True)
class SalvarItemCatalogoOutput:
    """Saída de gravação com a identidade do item salvo."""

    identificador: UUID


@dataclass(frozen=True, slots=True)
class RemoverItemCatalogoOutput:
    """Saída da remoção, distinguindo item existente de ausente."""

    removido: bool


@dataclass(frozen=True, slots=True)
class ListarCatalogoOutput:
    """Saída de listagem em tupla imutável de DTOs."""

    itens: tuple[ItemCatalogoDTO, ...]

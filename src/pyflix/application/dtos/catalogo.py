"""DTOs e estratégias de conversão do catálogo."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol
from uuid import UUID

from pyflix.domain.entities.episodio import Episodio
from pyflix.domain.entities.filme import Filme
from pyflix.domain.entities.item_catalogo import ItemCatalogo
from pyflix.domain.entities.serie import Serie
from pyflix.domain.entities.tipo_midia import TipoMidia
from pyflix.domain.exceptions import DadoInvalidoError, TipoNaoSuportadoError
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa, FaixaEtaria
from pyflix.domain.value_objects.duracao import Duracao


@dataclass(frozen=True, slots=True)
class BuscarItemCatalogoInput:
    """Entrada primitiva para buscar uma raiz do catálogo pela identidade."""

    identificador: UUID


@dataclass(frozen=True, slots=True)
class RemoverItemCatalogoInput:
    """Entrada primitiva para remover uma raiz do catálogo pela identidade."""

    identificador: UUID


@dataclass(frozen=True, slots=True)
class EpisodioInput:
    """Dados primitivos de um episódio recebido junto com a série."""

    titulo: str
    temporada: int
    numero: int
    duracao_minutos: int
    classificacao_idade_minima: int
    identificador: UUID | None = None


@dataclass(frozen=True, slots=True)
class SalvarFilmeInput:
    """Dados primitivos necessários para criar ou atualizar um filme."""

    titulo: str
    duracao_minutos: int
    classificacao_idade_minima: int
    avaliacao: Decimal | None = None
    identificador: UUID | None = None


@dataclass(frozen=True, slots=True)
class SalvarSerieInput:
    """Dados primitivos de uma série e dos episódios do seu agregado."""

    titulo: str
    classificacao_idade_minima: int
    episodios: tuple[EpisodioInput, ...] = ()
    identificador: UUID | None = None


type SalvarItemCatalogoInput = SalvarFilmeInput | SalvarSerieInput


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
    """Contrato comum às estratégias de conversão das raízes do catálogo."""

    def criar_entidade(self, entrada: SalvarItemCatalogoInput) -> ItemCatalogo:
        """Cria uma entidade validada a partir de uma entrada primitiva."""
        ...

    def mapear(self, item: ItemCatalogo) -> ItemCatalogoDTO:
        """Converte uma entidade para seu DTO específico."""
        ...


def _criar_classificacao(idade_minima: int) -> ClassificacaoIndicativa:
    """Converte a idade primitiva em um objeto de valor válido."""
    try:
        faixa_etaria = FaixaEtaria(idade_minima)
    except ValueError as erro:
        raise DadoInvalidoError("Use uma faixa etária válida de FaixaEtaria.") from erro
    return ClassificacaoIndicativa(faixa_etaria)


class FilmeDTOMapper:
    """Strategy que converte dados de entrada e saída de filmes."""

    def criar_entidade(self, entrada: SalvarItemCatalogoInput) -> Filme:
        """Cria Filme com objetos de valor a partir dos dados primitivos."""
        if type(entrada) is not SalvarFilmeInput:
            raise TipoNaoSuportadoError(f"FilmeDTOMapper não aceita {type(entrada).__name__}.")
        avaliacao = Avaliacao(entrada.avaliacao) if entrada.avaliacao is not None else None
        return Filme(
            titulo=entrada.titulo,
            duracao=Duracao(entrada.duracao_minutos),
            classificacao=_criar_classificacao(entrada.classificacao_idade_minima),
            avaliacao=avaliacao,
            identificador=entrada.identificador,
        )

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
    """Strategy que converte dados de entrada e saída de séries."""

    def criar_entidade(self, entrada: SalvarItemCatalogoInput) -> Serie:
        """Cria Série e adiciona cada episódio por meio da raiz do agregado."""
        if type(entrada) is not SalvarSerieInput:
            raise TipoNaoSuportadoError(f"SerieDTOMapper não aceita {type(entrada).__name__}.")
        serie = Serie(
            titulo=entrada.titulo,
            classificacao=_criar_classificacao(entrada.classificacao_idade_minima),
            identificador=entrada.identificador,
        )
        for episodio_input in entrada.episodios:
            episodio = Episodio(
                titulo=episodio_input.titulo,
                temporada=episodio_input.temporada,
                numero=episodio_input.numero,
                duracao=Duracao(episodio_input.duracao_minutos),
                classificacao=_criar_classificacao(episodio_input.classificacao_idade_minima),
                identificador=episodio_input.identificador,
            )
            serie.adicionar_episodio(episodio)
        return serie

    def mapear(self, item: ItemCatalogo) -> SerieDTO:
        """Converte a série e seus episódios ordenados para DTOs imutáveis."""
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
        self._mappers: dict[type[object], MapperDeItemCatalogo] = (
            {
                Filme: FilmeDTOMapper(),
                Serie: SerieDTOMapper(),
            }
            if mappers is None
            else dict(mappers)
        )
        self._tipos_de_entrada: dict[type[object], type[object]] = {
            SalvarFilmeInput: Filme,
            SalvarSerieInput: Serie,
        }

    def mapear(self, item: ItemCatalogo) -> ItemCatalogoDTO:
        """Seleciona uma estratégia pela classe concreta da entidade."""
        mapper = self._mappers.get(type(item))
        if mapper is None:
            raise TipoNaoSuportadoError(f"Tipo de catálogo não registrado: {type(item).__name__}.")
        return mapper.mapear(item)

    def criar_entidade(self, entrada: SalvarItemCatalogoInput) -> ItemCatalogo:
        """Seleciona uma estratégia pelo tipo de entrada e cria a entidade."""
        tipo_entidade = self._tipos_de_entrada.get(type(entrada))
        mapper = self._mappers.get(tipo_entidade) if tipo_entidade is not None else None
        if mapper is None:
            raise TipoNaoSuportadoError(f"Tipo de entrada não registrado: {type(entrada).__name__}.")
        return mapper.criar_entidade(entrada)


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

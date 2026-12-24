"""Strategies para converter entidades do domínio em modelos ORM e vice-versa."""

from typing import Protocol

from pyflix.domain.entities.episodio import Episodio
from pyflix.domain.entities.filme import Filme
from pyflix.domain.entities.item_catalogo import ItemCatalogo
from pyflix.domain.entities.serie import Serie
from pyflix.domain.exceptions import TipoNaoSuportadoError
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa, FaixaEtaria
from pyflix.domain.value_objects.duracao import Duracao
from pyflix.infrastructure.database.models import EpisodioModel, FilmeModel, ModeloCatalogo, SerieModel


class DataMapper(Protocol):
    """Contrato das estratégias de conversão entre domínio e persistência."""

    def para_modelo(self, entidade: ItemCatalogo) -> ModeloCatalogo:
        """Converte uma raiz do domínio para seu modelo ORM."""
        ...

    def para_entidade(self, modelo: ModeloCatalogo) -> ItemCatalogo:
        """Reconstrói uma raiz do domínio a partir do modelo ORM."""
        ...


class FilmeDataMapper:
    """Strategy de conversão do agregado Filme."""

    def para_modelo(self, entidade: ItemCatalogo) -> FilmeModel:
        """Converte um filme para a tabela filmes."""
        if type(entidade) is not Filme:
            raise TipoNaoSuportadoError(f"FilmeDataMapper não aceita {type(entidade).__name__}.")
        filme = entidade
        return FilmeModel(
            id=filme.identificador,
            titulo=filme.titulo,
            classificacao=filme.classificacao.idade_minima.value,
            duracao_minutos=filme.duracao.minutos,
            avaliacao=filme.avaliacao.valor if filme.avaliacao is not None else None,
        )

    def para_entidade(self, modelo: ModeloCatalogo) -> Filme:
        """Reconstrói um filme com seus objetos de valor."""
        if type(modelo) is not FilmeModel:
            raise TipoNaoSuportadoError(f"FilmeDataMapper não aceita {type(modelo).__name__}.")
        filme_model = modelo
        avaliacao = Avaliacao(filme_model.avaliacao) if filme_model.avaliacao is not None else None
        return Filme(
            titulo=filme_model.titulo,
            duracao=Duracao(filme_model.duracao_minutos),
            classificacao=ClassificacaoIndicativa(FaixaEtaria(filme_model.classificacao)),
            avaliacao=avaliacao,
            identificador=filme_model.id,
        )


class SerieDataMapper:
    """Strategy de conversão do agregado Serie, incluindo seus episódios."""

    def para_modelo(self, entidade: ItemCatalogo) -> SerieModel:
        """Converte uma série e seus episódios nas tabelas relacionadas."""
        if type(entidade) is not Serie:
            raise TipoNaoSuportadoError(f"SerieDataMapper não aceita {type(entidade).__name__}.")
        serie = entidade
        modelo = SerieModel(
            id=serie.identificador,
            titulo=serie.titulo,
            classificacao=serie.classificacao.idade_minima.value,
        )
        modelo.episodios = [
            EpisodioModel(
                id=episodio.identificador,
                titulo=episodio.titulo,
                temporada=episodio.temporada,
                numero=episodio.numero,
                duracao_minutos=episodio.duracao.minutos,
                classificacao=episodio.classificacao.idade_minima.value,
            )
            for episodio in serie.episodios
        ]
        return modelo

    def para_entidade(self, modelo: ModeloCatalogo) -> Serie:
        """Reconstrói uma série respeitando as invariantes do agregado."""
        if type(modelo) is not SerieModel:
            raise TipoNaoSuportadoError(f"SerieDataMapper não aceita {type(modelo).__name__}.")
        serie_model = modelo
        serie = Serie(
            titulo=serie_model.titulo,
            classificacao=ClassificacaoIndicativa(FaixaEtaria(serie_model.classificacao)),
            identificador=serie_model.id,
        )
        for episodio_model in serie_model.episodios:
            episodio = Episodio(
                titulo=episodio_model.titulo,
                temporada=episodio_model.temporada,
                numero=episodio_model.numero,
                duracao=Duracao(episodio_model.duracao_minutos),
                classificacao=ClassificacaoIndicativa(FaixaEtaria(episodio_model.classificacao)),
                identificador=episodio_model.id,
            )
            serie.adicionar_episodio(episodio)
        return serie


class RegistroDeDataMappers:
    """Registro explícito de estratégias ORM por tipo concreto de entidade e modelo."""

    def __init__(self, mappers: dict[type[object], DataMapper] | None = None) -> None:
        self._mappers: dict[type[object], DataMapper] = (
            {Filme: FilmeDataMapper(), Serie: SerieDataMapper()} if mappers is None else dict(mappers)
        )
        self._tipos_de_modelo: dict[type[object], type[object]] = {
            FilmeModel: Filme,
            SerieModel: Serie,
        }

    def para_modelo(self, entidade: ItemCatalogo) -> ModeloCatalogo:
        """Seleciona a estratégia pelo tipo concreto da entidade."""
        mapper = self._mappers.get(type(entidade))
        if mapper is None:
            raise TipoNaoSuportadoError(f"Tipo de entidade não registrado: {type(entidade).__name__}.")
        return mapper.para_modelo(entidade)

    def para_entidade(self, modelo: ModeloCatalogo) -> ItemCatalogo:
        """Seleciona a estratégia pelo tipo concreto do modelo ORM."""
        tipo_entidade = self._tipos_de_modelo.get(type(modelo))
        mapper = self._mappers.get(tipo_entidade) if tipo_entidade is not None else None
        if mapper is None:
            raise TipoNaoSuportadoError(f"Tipo de modelo não registrado: {type(modelo).__name__}.")
        return mapper.para_entidade(modelo)

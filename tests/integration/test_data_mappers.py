"""Testes de integração das estratégias de mapeamento domínio-ORM."""

from decimal import Decimal
from uuid import uuid4

from pyflix.domain.entities.episodio import Episodio
from pyflix.domain.entities.filme import Filme
from pyflix.domain.entities.serie import Serie
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa, FaixaEtaria
from pyflix.domain.value_objects.duracao import Duracao
from pyflix.infrastructure.database.data_mappers import RegistroDeDataMappers
from pyflix.infrastructure.database.models import EpisodioModel, FilmeModel, SerieModel


def test_mapeia_filme_do_dominio_para_orm_e_de_volta() -> None:
    """Preserva identidade e objetos de valor ao converter um filme."""
    filme = Filme(
        titulo="Filme de teste",
        duracao=Duracao(120),
        classificacao=ClassificacaoIndicativa(FaixaEtaria.DOZE),
        avaliacao=Avaliacao(Decimal("8.75")),
        identificador=uuid4(),
    )
    registro = RegistroDeDataMappers()

    modelo = registro.para_modelo(filme)
    recuperado = registro.para_entidade(modelo)

    assert isinstance(modelo, FilmeModel)
    assert isinstance(recuperado, Filme)
    assert recuperado.identificador == filme.identificador
    assert recuperado.duracao == filme.duracao
    assert recuperado.classificacao == filme.classificacao
    assert recuperado.avaliacao == filme.avaliacao


def test_mapeia_serie_e_episodios_preservando_agregado() -> None:
    """Converte episódios como parte da série e reconstrói a ordem do agregado."""
    serie = Serie(
        titulo="Série de teste",
        classificacao=ClassificacaoIndicativa(FaixaEtaria.CATORZE),
        identificador=uuid4(),
    )
    serie.adicionar_episodio(
        Episodio(
            titulo="Episódio dois",
            temporada=1,
            numero=2,
            duracao=Duracao(42),
            classificacao=ClassificacaoIndicativa(FaixaEtaria.DOZE),
        )
    )
    serie.adicionar_episodio(
        Episodio(
            titulo="Episódio um",
            temporada=1,
            numero=1,
            duracao=Duracao(40),
            classificacao=ClassificacaoIndicativa(FaixaEtaria.DEZ),
        )
    )
    registro = RegistroDeDataMappers()

    modelo = registro.para_modelo(serie)
    recuperada = registro.para_entidade(modelo)

    assert isinstance(modelo, SerieModel)
    assert all(isinstance(item, EpisodioModel) for item in modelo.episodios)
    assert isinstance(recuperada, Serie)
    assert recuperada.identificador == serie.identificador
    assert [(item.temporada, item.numero) for item in recuperada.episodios] == [(1, 1), (1, 2)]
    assert recuperada.duracao_total_minutos == 82

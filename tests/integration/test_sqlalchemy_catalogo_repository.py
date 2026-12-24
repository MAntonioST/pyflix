"""Testes de integração do repositório e da unidade de trabalho SQLAlchemy."""

from collections.abc import Iterator
from decimal import Decimal
from uuid import UUID

import pytest
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from pyflix.application.ports import CatalogoRepository, UnitOfWork
from pyflix.domain.entities.episodio import Episodio
from pyflix.domain.entities.filme import Filme
from pyflix.domain.entities.serie import Serie
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa, FaixaEtaria
from pyflix.domain.value_objects.duracao import Duracao
from pyflix.infrastructure import SqlAlchemyUnitOfWork
from pyflix.infrastructure.database.base import Base
from pyflix.infrastructure.database.models import EpisodioModel
from pyflix.infrastructure.database.session import create_database_engine, create_session_factory


@pytest.fixture
def database_engine() -> Iterator[Engine]:
    """Cria um banco SQLite isolado para cada teste de integração."""
    engine = create_database_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def session_factory(database_engine: Engine) -> sessionmaker[Session]:
    """Fornece sessões vinculadas ao banco de teste isolado."""
    return create_session_factory(database_engine)


def criar_filme(titulo: str = "Filme de teste") -> Filme:
    """Cria um filme válido para os testes de persistência."""
    return Filme(
        titulo=titulo,
        duracao=Duracao(100),
        classificacao=ClassificacaoIndicativa(FaixaEtaria.LIVRE),
        avaliacao=Avaliacao(Decimal("8.50")),
    )


def criar_serie(identificador: UUID | None = None, titulo: str = "Série de teste") -> Serie:
    """Cria uma série válida com um episódio agregado."""
    serie = Serie(
        titulo=titulo,
        classificacao=ClassificacaoIndicativa(FaixaEtaria.CATORZE),
        identificador=identificador,
    )
    serie.adicionar_episodio(
        Episodio(
            titulo="Episódio piloto",
            temporada=1,
            numero=1,
            duracao=Duracao(42),
            classificacao=ClassificacaoIndicativa(FaixaEtaria.DOZE),
        )
    )
    return serie


def test_repositorio_sqlalchemy_satisfaz_porta_de_catalogo(session_factory: sessionmaker[Session]) -> None:
    """Confirma que os adaptadores implementam os contratos da aplicação."""
    with SqlAlchemyUnitOfWork(session_factory) as transacao:
        repositorio: CatalogoRepository = transacao.catalogo
        assert repositorio.listar() == []
        transacao.commit()

    uow: UnitOfWork = SqlAlchemyUnitOfWork(session_factory)
    with uow as transacao:
        transacao.catalogo.listar()
        transacao.commit()


def test_unidade_de_trabalho_persiste_e_recupera_filme(session_factory: sessionmaker[Session]) -> None:
    """Persiste filme confirmado e o recupera em outra transação."""
    filme = criar_filme()
    uow = SqlAlchemyUnitOfWork(session_factory)

    with uow as transacao:
        transacao.catalogo.salvar(filme)
        transacao.commit()

    with uow as transacao:
        recuperado = transacao.catalogo.buscar_por_id(filme.identificador)
        transacao.commit()

    assert recuperado == filme


def test_repositorio_lista_filmes_e_series(session_factory: sessionmaker[Session]) -> None:
    """Retorna os dois tipos de raiz do catálogo."""
    filme = criar_filme()
    serie = criar_serie()
    uow = SqlAlchemyUnitOfWork(session_factory)

    with uow as transacao:
        transacao.catalogo.salvar(filme)
        transacao.catalogo.salvar(serie)
        transacao.commit()

    with uow as transacao:
        itens = transacao.catalogo.listar()
        transacao.commit()

    assert set(itens) == {filme, serie}


def test_repositorio_persiste_serie_e_episodios_como_agregado(
    session_factory: sessionmaker[Session],
) -> None:
    """Reconstrói episódios em ordem na série recuperada."""
    serie = criar_serie()
    serie.adicionar_episodio(
        Episodio(
            titulo="Segundo episódio",
            temporada=1,
            numero=2,
            duracao=Duracao(45),
            classificacao=ClassificacaoIndicativa(FaixaEtaria.DOZE),
        )
    )
    uow = SqlAlchemyUnitOfWork(session_factory)

    with uow as transacao:
        transacao.catalogo.salvar(serie)
        transacao.commit()

    with uow as transacao:
        recuperada = transacao.catalogo.buscar_por_id(serie.identificador)
        transacao.commit()

    assert isinstance(recuperada, Serie)
    assert [(episodio.temporada, episodio.numero) for episodio in recuperada.episodios] == [(1, 1), (1, 2)]
    assert recuperada.duracao_total_minutos == 87


def test_repositorio_atualiza_episodios_e_remove_orfaos(session_factory: sessionmaker[Session]) -> None:
    """Atualiza o agregado e apaga episódios removidos em cascata."""
    serie = criar_serie()
    uow = SqlAlchemyUnitOfWork(session_factory)
    with uow as transacao:
        transacao.catalogo.salvar(serie)
        transacao.commit()

    atualizada = Serie(
        titulo=serie.titulo,
        classificacao=serie.classificacao,
        identificador=serie.identificador,
    )
    atualizada.adicionar_episodio(
        Episodio(
            titulo="Episódio substituto",
            temporada=1,
            numero=1,
            duracao=Duracao(50),
            classificacao=ClassificacaoIndicativa(FaixaEtaria.DOZE),
        )
    )
    with uow as transacao:
        transacao.catalogo.salvar(atualizada)
        transacao.commit()

    with session_factory() as session:
        episodios = session.query(EpisodioModel).filter_by(serie_id=serie.identificador).all()

    assert len(episodios) == 1
    assert episodios[0].titulo == "Episódio substituto"


def test_unidade_de_trabalho_descarta_alteracao_sem_commit(session_factory: sessionmaker[Session]) -> None:
    """Reverte alterações quando o escopo termina sem confirmação explícita."""
    filme = criar_filme()
    uow = SqlAlchemyUnitOfWork(session_factory)

    with uow as transacao:
        transacao.catalogo.salvar(filme)

    with uow as transacao:
        recuperado = transacao.catalogo.buscar_por_id(filme.identificador)
        transacao.commit()

    assert recuperado is None


def test_unidade_de_trabalho_descarta_alteracao_em_excecao(session_factory: sessionmaker[Session]) -> None:
    """Reverte alterações quando uma exceção encerra o escopo transacional."""
    filme = criar_filme()
    uow = SqlAlchemyUnitOfWork(session_factory)

    with pytest.raises(RuntimeError, match="falha simulada"):
        with uow as transacao:
            transacao.catalogo.salvar(filme)
            raise RuntimeError("falha simulada")

    with uow as transacao:
        recuperado = transacao.catalogo.buscar_por_id(filme.identificador)
        transacao.commit()

    assert recuperado is None


def test_repositorio_remove_filme_e_informa_quando_nao_existe(session_factory: sessionmaker[Session]) -> None:
    """Remove item existente e retorna False para uma identidade ausente."""
    filme = criar_filme()
    uow = SqlAlchemyUnitOfWork(session_factory)
    with uow as transacao:
        transacao.catalogo.salvar(filme)
        transacao.commit()

    with uow as transacao:
        assert transacao.catalogo.remover(filme.identificador) is True
        transacao.commit()

    with uow as transacao:
        assert transacao.catalogo.buscar_por_id(filme.identificador) is None
        assert transacao.catalogo.remover(filme.identificador) is False
        transacao.commit()


def test_repositorio_remove_serie_com_seus_episodios(session_factory: sessionmaker[Session]) -> None:
    """Remove série e confirma que seus episódios também foram removidos."""
    serie = criar_serie()
    uow = SqlAlchemyUnitOfWork(session_factory)
    with uow as transacao:
        transacao.catalogo.salvar(serie)
        transacao.commit()

    with uow as transacao:
        assert transacao.catalogo.remover(serie.identificador) is True
        transacao.commit()

    with session_factory() as session:
        assert session.query(EpisodioModel).filter_by(serie_id=serie.identificador).count() == 0

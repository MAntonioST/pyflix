"""Contrato compartilhado pelos adaptadores de catálogo."""

from collections.abc import Callable, Iterator
from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from pyflix.application.ports import UnitOfWork
from pyflix.domain.entities.episodio import Episodio
from pyflix.domain.entities.filme import Filme
from pyflix.domain.entities.serie import Serie
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa, FaixaEtaria
from pyflix.domain.value_objects.duracao import Duracao
from pyflix.infrastructure.database.base import Base
from pyflix.infrastructure.database.session import create_database_engine, create_session_factory
from pyflix.infrastructure.sqlalchemy_unit_of_work import SqlAlchemyUnitOfWork
from pyflix.infrastructure.unit_of_work import InMemoryUnitOfWork


@pytest.fixture
def database_engine() -> Iterator[Engine]:
    """Cria um banco SQLite isolado para o adaptador relacional."""
    engine = create_database_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def session_factory(database_engine: Engine) -> sessionmaker[Session]:
    """Fornece sessões do banco SQLite isolado."""
    return create_session_factory(database_engine)


@pytest.fixture(params=("memoria", "sqlalchemy"), ids=("em-memoria", "sqlalchemy"))
def unit_of_work_factory(
    request: pytest.FixtureRequest,
    session_factory: sessionmaker[Session],
) -> Callable[[], UnitOfWork]:
    """Entrega a mesma porta de transação para ambos os adaptadores."""
    if request.param == "memoria":
        transacao = InMemoryUnitOfWork()
        return lambda: transacao
    transacao = SqlAlchemyUnitOfWork(session_factory)
    return lambda: transacao


def criar_filme(
    titulo: str = "Filme do contrato",
    identificador: UUID | None = None,
) -> Filme:
    """Cria um filme válido com identidade controlável pelo teste."""
    return Filme(
        titulo=titulo,
        duracao=Duracao(100),
        classificacao=ClassificacaoIndicativa(FaixaEtaria.LIVRE),
        avaliacao=Avaliacao(Decimal("8.50")),
        identificador=identificador,
    )


def criar_serie(identificador: UUID | None = None, titulo: str = "Série do contrato") -> Serie:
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


def test_catalogo_vazio_e_busca_sem_resultado(unit_of_work_factory: Callable[[], UnitOfWork]) -> None:
    """Começa vazio e retorna None para identidade inexistente."""
    with unit_of_work_factory() as transacao:
        assert transacao.catalogo.listar() == []
        assert transacao.catalogo.buscar_por_id(uuid4()) is None
        transacao.commit()


def test_salvar_e_buscar_filme(unit_of_work_factory: Callable[[], UnitOfWork]) -> None:
    """Persiste um filme e o recupera com os mesmos dados de domínio."""
    filme = criar_filme()
    with unit_of_work_factory() as transacao:
        transacao.catalogo.salvar(filme)
        transacao.commit()

    with unit_of_work_factory() as transacao:
        recuperado = transacao.catalogo.buscar_por_id(filme.identificador)
        transacao.commit()

    assert recuperado == filme
    assert isinstance(recuperado, Filme)
    assert recuperado is not filme


def test_salvar_e_buscar_serie_com_episodios(unit_of_work_factory: Callable[[], UnitOfWork]) -> None:
    """Persiste a série como raiz e preserva o conteúdo dos episódios."""
    serie = criar_serie()
    with unit_of_work_factory() as transacao:
        transacao.catalogo.salvar(serie)
        transacao.commit()

    with unit_of_work_factory() as transacao:
        recuperada = transacao.catalogo.buscar_por_id(serie.identificador)
        transacao.commit()

    assert isinstance(recuperada, Serie)
    assert recuperada == serie
    assert len(recuperada.episodios) == 1
    episodio = recuperada.episodios[0]
    assert (episodio.titulo, episodio.temporada, episodio.numero, episodio.duracao.minutos) == (
        "Episódio piloto",
        1,
        1,
        42,
    )


def test_listar_retorna_filmes_e_series(unit_of_work_factory: Callable[[], UnitOfWork]) -> None:
    """Lista todas as raízes, independentemente do tipo concreto."""
    filme = criar_filme()
    serie = criar_serie()
    with unit_of_work_factory() as transacao:
        transacao.catalogo.salvar(filme)
        transacao.catalogo.salvar(serie)
        transacao.commit()

    with unit_of_work_factory() as transacao:
        itens = transacao.catalogo.listar()
        transacao.commit()

    assert len(itens) == 2
    assert set(itens) == {filme, serie}


def test_salvar_mesma_identidade_atualiza_filme(unit_of_work_factory: Callable[[], UnitOfWork]) -> None:
    """Atualiza os dados de um filme sem criar uma segunda raiz."""
    identificador = uuid4()
    with unit_of_work_factory() as transacao:
        transacao.catalogo.salvar(criar_filme("Título original", identificador))
        transacao.commit()

    atualizado = criar_filme("Título atualizado", identificador)
    with unit_of_work_factory() as transacao:
        transacao.catalogo.salvar(atualizado)
        transacao.commit()

    with unit_of_work_factory() as transacao:
        itens = transacao.catalogo.listar()
        recuperado = transacao.catalogo.buscar_por_id(identificador)
        transacao.commit()

    assert len(itens) == 1
    assert recuperado == atualizado
    assert recuperado.titulo == "Título atualizado"


def test_salvar_mesma_identidade_substitui_episodios_da_serie(
    unit_of_work_factory: Callable[[], UnitOfWork],
) -> None:
    """Atualiza a raiz e substitui os episódios do agregado persistido."""
    identificador = uuid4()
    with unit_of_work_factory() as transacao:
        transacao.catalogo.salvar(criar_serie(identificador))
        transacao.commit()

    atualizada = Serie(
        titulo="Série atualizada",
        classificacao=ClassificacaoIndicativa(FaixaEtaria.CATORZE),
        identificador=identificador,
    )
    atualizada.adicionar_episodio(
        Episodio(
            titulo="Novo episódio",
            temporada=2,
            numero=1,
            duracao=Duracao(51),
            classificacao=ClassificacaoIndicativa(FaixaEtaria.DOZE),
        )
    )
    with unit_of_work_factory() as transacao:
        transacao.catalogo.salvar(atualizada)
        transacao.commit()

    with unit_of_work_factory() as transacao:
        recuperada = transacao.catalogo.buscar_por_id(identificador)
        transacao.commit()

    assert isinstance(recuperada, Serie)
    assert recuperada.titulo == "Série atualizada"
    assert len(recuperada.episodios) == 1
    assert recuperada.episodios[0].titulo == "Novo episódio"
    assert recuperada.duracao_total_minutos == 51


def test_remover_existente_e_ausente(unit_of_work_factory: Callable[[], UnitOfWork]) -> None:
    """Retorna True ao remover uma raiz e False quando ela não existe."""
    filme = criar_filme()
    with unit_of_work_factory() as transacao:
        transacao.catalogo.salvar(filme)
        transacao.commit()

    with unit_of_work_factory() as transacao:
        assert transacao.catalogo.remover(filme.identificador) is True
        transacao.commit()

    with unit_of_work_factory() as transacao:
        assert transacao.catalogo.remover(filme.identificador) is False
        transacao.commit()

    with unit_of_work_factory() as transacao:
        assert transacao.catalogo.buscar_por_id(filme.identificador) is None
        transacao.commit()


def test_unidade_de_trabalho_reverte_operacao_sem_commit(
    unit_of_work_factory: Callable[[], UnitOfWork],
) -> None:
    """Descarta alterações ao encerrar o escopo sem commit explícito."""
    filme = criar_filme()
    with unit_of_work_factory() as transacao:
        transacao.catalogo.salvar(filme)

    with unit_of_work_factory() as transacao:
        assert transacao.catalogo.buscar_por_id(filme.identificador) is None
        transacao.commit()


def test_unidade_de_trabalho_reverte_operacao_em_excecao(
    unit_of_work_factory: Callable[[], UnitOfWork],
) -> None:
    """Descarta alterações quando uma exceção interrompe a transação."""
    filme = criar_filme()
    with pytest.raises(RuntimeError, match="falha do contrato"):
        with unit_of_work_factory() as transacao:
            transacao.catalogo.salvar(filme)
            raise RuntimeError("falha do contrato")

    with unit_of_work_factory() as transacao:
        assert transacao.catalogo.buscar_por_id(filme.identificador) is None
        transacao.commit()

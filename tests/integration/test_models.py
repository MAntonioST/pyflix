"""Testes de integração dos modelos ORM do catálogo."""

from decimal import Decimal
from uuid import uuid4

from sqlalchemy import text
from sqlalchemy.orm import Session

from pyflix.infrastructure.database.base import Base
from pyflix.infrastructure.database.models import EpisodioModel, FilmeModel, SerieModel
from pyflix.infrastructure.database.session import create_database_engine


def test_persiste_filme_serie_e_episodios_em_tabelas_separadas() -> None:
    """Confirma tabelas distintas, relação da série e ordenação dos episódios."""
    engine = create_database_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    identificador_serie = uuid4()
    identificador_filme = uuid4()
    serie = SerieModel(id=identificador_serie, titulo="Série de teste", classificacao=12)
    serie.episodios = [
        EpisodioModel(
            id=uuid4(),
            titulo="Segundo episódio",
            temporada=1,
            numero=2,
            duracao_minutos=42,
            classificacao=10,
        ),
        EpisodioModel(
            id=uuid4(),
            titulo="Primeiro episódio",
            temporada=1,
            numero=1,
            duracao_minutos=40,
            classificacao=10,
        ),
    ]
    filme = FilmeModel(
        id=identificador_filme,
        titulo="Filme de teste",
        classificacao=10,
        duracao_minutos=120,
        avaliacao=Decimal("8.75"),
    )

    try:
        with Session(engine) as session:
            session.add_all([serie, filme])
            session.commit()
            session.expire_all()
            serie_recuperada = session.get(SerieModel, identificador_serie)
            filme_recuperado = session.get(FilmeModel, identificador_filme)

            assert set(Base.metadata.tables) == {"filmes", "series", "episodios"}
            assert serie_recuperada is not None
            assert [episodio.numero for episodio in serie_recuperada.episodios] == [1, 2]
            assert filme_recuperado is not None
            assert filme_recuperado.avaliacao == Decimal("8.75")
    finally:
        engine.dispose()


def test_excluir_serie_remove_episodios_pela_chave_estrangeira() -> None:
    """Confirma que ON DELETE CASCADE do SQLite remove episódios órfãos."""
    engine = create_database_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    identificador = uuid4()
    serie = SerieModel(id=identificador, titulo="Série de teste", classificacao=12)
    serie.episodios = [
        EpisodioModel(
            id=uuid4(),
            titulo="Episódio",
            temporada=1,
            numero=1,
            duracao_minutos=40,
            classificacao=10,
        )
    ]

    try:
        with Session(engine) as session:
            session.add(serie)
            session.commit()
            session.execute(
                text("DELETE FROM series WHERE id = :identificador"),
                {"identificador": identificador.hex},
            )
            session.commit()
            assert session.query(EpisodioModel).count() == 0
    finally:
        engine.dispose()

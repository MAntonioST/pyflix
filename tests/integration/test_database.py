"""Testes de integração da configuração do banco de dados."""

from sqlalchemy.orm import Session

from pyflix.infrastructure.database.session import create_database_engine, create_session_factory


def test_create_database_engine_configura_sqlite() -> None:
    """Confirma que o engine aceita uma URL SQLite em memória."""
    engine = create_database_engine("sqlite:///:memory:")

    try:
        assert engine.dialect.name == "sqlite"
    finally:
        engine.dispose()


def test_create_session_factory_cria_uma_sessao() -> None:
    """Confirma que a fábrica produz uma sessão SQLAlchemy."""
    engine = create_database_engine("sqlite:///:memory:")
    session_factory = create_session_factory(engine)

    try:
        with session_factory() as session:
            assert isinstance(session, Session)
    finally:
        engine.dispose()


def test_create_database_engine_habilita_chaves_estrangeiras_no_sqlite() -> None:
    """Confirma que cada conexão SQLite aplica PRAGMA foreign_keys=ON."""
    engine = create_database_engine("sqlite:///:memory:")

    try:
        with engine.connect() as connection:
            assert connection.exec_driver_sql("PRAGMA foreign_keys").scalar_one() == 1
    finally:
        engine.dispose()

"""Testes de integração da configuração básica do banco de dados."""

from sqlalchemy.orm import Session  # Permite verificar o tipo da sessão criada.

from pyflix.infrastructure.database.session import (  # Importa as fábricas que estamos testando.
    create_database_engine,
    create_session_factory,
)


def test_create_database_engine_configura_sqlite() -> None:
    """Confirma que o engine aceita uma URL SQLite em memória."""
    engine = create_database_engine("sqlite:///:memory:")  # Usa banco temporário para o teste.

    try:  # Garante que o engine será descartado mesmo se a asserção falhar.
        assert engine.dialect.name == "sqlite"  # Verifica que a URL selecionou o dialeto esperado.
    finally:
        engine.dispose()  # Libera as conexões e recursos associados ao engine.


def test_create_session_factory_cria_uma_sessao() -> None:
    """Confirma que a fábrica produz uma sessão vinculada ao engine."""
    engine = create_database_engine("sqlite:///:memory:")  # Cria um banco isolado para o teste.
    session_factory = create_session_factory(engine)  # Injeta o engine na fábrica de sessões.

    try:  # A sessão e o engine devem ser fechados mesmo se o teste falhar.
        with session_factory() as session:  # O context manager fecha a sessão ao sair do bloco.
            assert isinstance(session, Session)  # Confirma que foi criada uma sessão SQLAlchemy.
    finally:
        engine.dispose()  # Libera os recursos do banco em memória.

"""Criação de engines e fábricas de sessão do SQLAlchemy."""

from sqlite3 import Connection as SQLiteConnection

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker


def _ativar_chaves_estrangeiras(conexao: SQLiteConnection, _registro: object) -> None:
    """Ativa as restrições de chave estrangeira em cada conexão SQLite."""
    cursor = conexao.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def create_database_engine(database_url: str, *, echo: bool = False) -> Engine:
    """Cria um engine, ativando chaves estrangeiras quando o banco é SQLite."""
    connect_args: dict[str, bool] = {}
    if database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    engine = create_engine(
        database_url,
        echo=echo,
        connect_args=connect_args,
    )
    if engine.dialect.name == "sqlite":
        event.listen(engine, "connect", _ativar_chaves_estrangeiras)
    return engine


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Cria uma fábrica de sessões vinculada ao engine recebido."""
    return sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

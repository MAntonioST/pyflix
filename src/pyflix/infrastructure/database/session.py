"""Criação explícita de engines e fábricas de sessão do SQLAlchemy."""

from sqlalchemy import Engine, create_engine  # Engine gerencia conexões; create_engine configura o acesso.
from sqlalchemy.orm import Session, sessionmaker  # Session representa uma unidade de trabalho com o banco.


def create_database_engine(database_url: str, *, echo: bool = False) -> Engine:
    """Cria um engine sem inicializar conexões até que sejam necessárias.

    Args:
        database_url: URL SQLAlchemy, por exemplo ``sqlite:///pyflix.db``.
        echo: Quando True, registra no log as instruções SQL executadas.

    Returns:
        Engine configurado para o banco indicado.

    """
    connect_args: dict[str, bool] = {}  # Bancos diferentes de SQLite não recebem opções específicas.

    if database_url.startswith("sqlite"):  # SQLite precisa desta opção para uso entre threads.
        connect_args["check_same_thread"] = (
            False  # Útil quando a API atende requisições em threads distintas.
        )

    return create_engine(  # A criação fica isolada para facilitar testes e configuração futura.
        database_url,  # A URL é fornecida pelo ponto de composição da aplicação.
        echo=echo,  # SQL só será impresso quando o chamador pedir explicitamente.
        connect_args=connect_args,  # Opções específicas do driver são passadas sem contaminar o domínio.
    )


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Cria uma fábrica de sessões vinculada ao engine recebido.

    Args:
        engine: Engine previamente configurado para o banco de dados.

    Returns:
        Fábrica que cria sessões independentes para unidades de trabalho.

    """
    return sessionmaker[Session](  # Cada chamada à fábrica produzirá uma nova Session.
        bind=engine,  # A sessão usa o engine recebido por injeção de dependência.
        autoflush=False,  # Evita enviar alterações ao banco antes do flush explícito ou commit.
        expire_on_commit=False,  # Mantém os atributos acessíveis após o commit da transação.
    )

"""Ambiente Alembic conectado às configurações e aos metadados do PyFlix."""

from alembic import context
from sqlalchemy import engine_from_config, pool

from pyflix.config import get_settings
from pyflix.infrastructure.database.base import Base

config = context.config
settings = get_settings()
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Gera SQL de migração sem abrir uma conexão com o banco."""
    context.configure(
        url=settings.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Executa migrações usando uma conexão criada pela configuração do Alembic."""
    config.set_main_option("sqlalchemy.url", settings.database_url.replace("%", "%%"))
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

"""Testes de integração das migrações Alembic."""

from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

from pyflix.config import get_settings


def test_initial_migration_creates_and_drops_catalog_tables(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Confirma que a revisão inicial sobe e reverte o esquema do catálogo."""
    database_url = f"sqlite:///{tmp_path / 'migration.db'}"
    monkeypatch.setenv("DATABASE_URL", database_url)
    get_settings.cache_clear()
    config = Config("alembic.ini")

    try:
        command.upgrade(config, "head")
        engine = create_engine(database_url)
        try:
            table_names = set(inspect(engine).get_table_names())
        finally:
            engine.dispose()
        assert {"filmes", "series", "episodios", "alembic_version"} <= table_names

        command.downgrade(config, "base")
        engine = create_engine(database_url)
        try:
            table_names = set(inspect(engine).get_table_names())
        finally:
            engine.dispose()
        assert not {"filmes", "series", "episodios"} & table_names
    finally:
        get_settings.cache_clear()

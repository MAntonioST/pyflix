"""Testes unitários das configurações carregadas do ambiente."""

import pytest

from pyflix.config import Settings


def test_settings_usa_valores_padrao_quando_ambiente_esta_vazio(monkeypatch: pytest.MonkeyPatch) -> None:
    """Confirma os valores padrão quando variáveis e arquivo .env são ignorados."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("SQL_ECHO", raising=False)

    settings = Settings(_env_file=None)

    assert settings.database_url == "sqlite:///./pyflix.db"
    assert settings.sql_echo is False


def test_settings_carrega_valores_de_variaveis_de_ambiente(monkeypatch: pytest.MonkeyPatch) -> None:
    """Confirma que as variáveis de ambiente substituem os valores padrão."""
    monkeypatch.setenv("DATABASE_URL", "sqlite:///./test.db")
    monkeypatch.setenv("SQL_ECHO", "true")

    settings = Settings(_env_file=None)

    assert settings.database_url == "sqlite:///./test.db"
    assert settings.sql_echo is True

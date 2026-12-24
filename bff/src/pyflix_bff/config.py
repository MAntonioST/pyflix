"""Configuração do endereço da API principal."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Settings:
    """Configuração imutável do BFF."""

    api_url: str = "http://127.0.0.1:8000/api/v1"

    @classmethod
    def from_environment(cls) -> Settings:
        """Carrega o endereço da API principal do ambiente."""
        return cls(api_url=os.getenv("PYFLIX_API_URL", "http://127.0.0.1:8000/api/v1").rstrip("/"))

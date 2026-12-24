"""Tipos concretos de item que pode integrar o catálogo."""

from enum import StrEnum


class TipoMidia(StrEnum):
    """Tipos de raiz aceitos no catálogo."""

    FILME = "filme"
    SERIE = "serie"

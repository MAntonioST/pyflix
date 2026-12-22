"""Ports do catálogo; contratos abstraem a persistência concreta."""

from pyflix.domain.repositories.catalogo import GravadorDeCatalogo, LeitorDeCatalogo

__all__ = ["GravadorDeCatalogo", "LeitorDeCatalogo"]

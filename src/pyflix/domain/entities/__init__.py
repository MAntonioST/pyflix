"""Entidades do domínio, com identidade e comportamento de negócio."""

from pyflix.domain.entities.episodio import Episodio
from pyflix.domain.entities.filme import Filme
from pyflix.domain.entities.midia import Midia
from pyflix.domain.entities.perfil import Perfil
from pyflix.domain.entities.serie import Serie
from pyflix.domain.entities.usuario import Usuario

__all__ = ["Episodio", "Filme", "Midia", "Perfil", "Serie", "Usuario"]

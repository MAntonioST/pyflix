"""Tipo união das raízes de agregado que podem integrar o catálogo."""

from pyflix.domain.entities.filme import Filme
from pyflix.domain.entities.serie import Serie

type ItemCatalogo = Filme | Serie

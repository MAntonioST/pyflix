"""Testes unitários do registro Strategy de Data Mappers."""

from typing import cast

import pytest

from pyflix.domain.entities.item_catalogo import ItemCatalogo
from pyflix.domain.exceptions import TipoNaoSuportadoError
from pyflix.infrastructure.database.data_mappers import RegistroDeDataMappers


def test_registro_rejeita_tipo_de_entidade_nao_suportado() -> None:
    """Informa erro de domínio quando não existe estratégia para a entidade."""
    item_nao_suportado = cast(ItemCatalogo, object())

    with pytest.raises(TipoNaoSuportadoError, match="Tipo de entidade não registrado"):
        RegistroDeDataMappers().para_modelo(item_nao_suportado)

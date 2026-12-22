"""Casos de uso disponíveis na camada de aplicação."""

from pyflix.application.use_cases.buscar_midia_por_id import BuscarMidiaPorId
from pyflix.application.use_cases.listar_catalogo import ListarCatalogo
from pyflix.application.use_cases.remover_midia import RemoverMidia
from pyflix.application.use_cases.salvar_midia import SalvarMidia

__all__ = [  # Lista deliberada evita expor nomes internos acidentalmente.
    "BuscarMidiaPorId",
    "ListarCatalogo",
    "RemoverMidia",
    "SalvarMidia",
]

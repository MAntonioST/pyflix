"""Objeto-valor que representa faixas etárias indicativas do catálogo."""

from dataclasses import dataclass  # Mantém igualdade e representação por valor.
from enum import IntEnum  # Enumeração ordenável para comparações de faixa etária.

from pyflix.domain.exceptions import DadoInvalidoError


class FaixaEtaria(IntEnum):  # IntEnum habilita comparação numérica segura entre as faixas.
    """Valores oficiais usados pelo modelo simplificado desta aplicação."""

    LIVRE = 0
    DEZ = 10
    DOZE = 12
    CATORZE = 14
    DEZESSEIS = 16
    DEZOITO = 18


@dataclass(frozen=True, slots=True)  # Instâncias válidas são imutáveis e comparáveis por valor.
class ClassificacaoIndicativa:
    """Classificação etária com regra para decidir se um perfil pode assistir."""

    idade_minima: FaixaEtaria

    def __post_init__(self) -> None:  # Valida até quando o objeto é construído diretamente.
        if not isinstance(self.idade_minima, FaixaEtaria):
            raise DadoInvalidoError("Use uma faixa etária válida de FaixaEtaria.")

    def permite_idade_maxima(self, limite: FaixaEtaria) -> bool:
        return self.idade_minima <= limite

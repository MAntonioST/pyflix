"""Objeto-valor que representa faixas etárias indicativas do catálogo."""

from dataclasses import dataclass  # Mantém igualdade e representação por valor.
from enum import IntEnum  # Enumeração ordenável para comparações de faixa etária.

from pyflix.domain.exceptions import ValorInvalidoError  # Erro para classificações não suportadas.


class FaixaEtaria(IntEnum):  # IntEnum habilita comparação numérica segura entre as faixas.
    """Valores oficiais usados pelo modelo simplificado desta aplicação."""

    LIVRE = 0  # Conteúdo livre para todas as idades.
    DEZ = 10  # Conteúdo não recomendado para menores de dez anos.
    DOZE = 12  # Conteúdo não recomendado para menores de doze anos.
    CATORZE = 14  # Conteúdo não recomendado para menores de catorze anos.
    DEZESSEIS = 16  # Conteúdo não recomendado para menores de dezesseis anos.
    DEZOITO = 18  # Conteúdo não recomendado para menores de dezoito anos.


@dataclass(frozen=True, slots=True)  # Instâncias válidas são imutáveis e comparáveis por valor.
class ClassificacaoIndicativa:
    """Classificação etária com regra para decidir se um perfil pode assistir."""

    idade_minima: FaixaEtaria  # Restringe valores às faixas previstas no enum.

    def __post_init__(self) -> None:  # Valida até quando o objeto é construído diretamente.
        if not isinstance(self.idade_minima, FaixaEtaria):
            # Não aceita números arbitrários, apesar de FaixaEtaria derivar de int.
            raise ValorInvalidoError("Use uma faixa etária válida de FaixaEtaria.")

    def permite_idade_maxima(self, limite: FaixaEtaria) -> bool:
        # Regra pura: um teto de perfil admite classificações iguais ou inferiores.
        return self.idade_minima <= limite

"""Objeto-valor para notas de conteúdo em uma escala de zero a dez."""

from dataclasses import dataclass  # Gera igualdade por valor para a nota.
from decimal import Decimal, InvalidOperation  # Decimal evita imprecisão binária de float.
from typing import cast  # Ajuda a tipagem estática após a checagem de número finito.

from pyflix.domain.exceptions import ValorInvalidoError  # Erro do domínio para nota inválida.


@dataclass(frozen=True, slots=True)  # O valor fica imutável depois da validação.
class Avaliacao:
    """Nota decimal inclusiva entre 0 e 10, com no máximo duas casas decimais."""

    valor: Decimal  # Decimal mantém representação previsível para valores decimais.

    def __post_init__(self) -> None:  # Normaliza e verifica o valor após __init__.
        try:  # A conversão pode falhar para textos ou números incompatíveis.
            numero = Decimal(str(self.valor))  # str evita importar imprecisão de floats para Decimal.
        except (InvalidOperation, ValueError) as erro:  # Traduz detalhe técnico em erro de domínio.
            raise ValorInvalidoError("A avaliação precisa ser um número decimal válido.") from erro
        if not numero.is_finite():  # NaN e infinitos não representam notas válidas.
            raise ValorInvalidoError("A avaliação deve ser um número finito.")
        if numero < Decimal("0") or numero > Decimal("10"):
            # A escala de avaliação inclui 0 e 10 como limites válidos.
            raise ValorInvalidoError("A avaliação deve estar entre 0 e 10.")
        expoente = cast(int, numero.as_tuple().exponent)  # Número finito garante expoente inteiro.
        if expoente < -2:  # Limita precisão para impedir casas extras inesperadas.
            raise ValorInvalidoError("A avaliação pode ter no máximo duas casas decimais.")
        object.__setattr__(self, "valor", numero)  # Define a forma canônica no dataclass congelado.

    def __float__(self) -> float:  # Conversão explícita permite uso em gráficos ou bibliotecas.
        return float(self.valor)  # O domínio conserva Decimal; conversão ocorre só sob solicitação.

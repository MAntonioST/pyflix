"""Objeto-valor para duração expressa em minutos inteiros."""

from dataclasses import dataclass  # Gera métodos de valor como igualdade e repr.

from pyflix.domain.exceptions import ValorInvalidoError  # Exceção para dados fora da regra.


@dataclass(frozen=True, slots=True)  # A duração não pode ser alterada depois de validada.
class Duracao:
    """Duração positiva, armazenada em minutos inteiros."""

    minutos: int  # Type hint documenta e permite análise estática do tipo esperado.

    def __post_init__(self) -> None:  # Executa validação após a construção automática.
        if isinstance(self.minutos, bool) or not isinstance(self.minutos, int):
            # bool herda de int em Python; a checagem explícita evita aceitar True como 1.
            raise ValorInvalidoError("A duração deve ser informada em minutos inteiros.")
        if self.minutos <= 0:  # Conteúdos precisam ter pelo menos um minuto de duração.
            raise ValorInvalidoError("A duração deve ser maior que zero minuto.")

"""Objeto-valor para endereços de e-mail normalizados e validados."""

import re  # Valida o formato básico sem depender de bibliotecas externas.
from dataclasses import dataclass  # Fornece a implementação padrão de igualdade.

from pyflix.domain.exceptions import ValorInvalidoError  # Erro claro para entrada inválida.


@dataclass(frozen=True, slots=True)  # frozen impede alteração; slots evita atributos extras.
class Email:
    """Representa um endereço de e-mail normalizado em letras minúsculas."""

    valor: str  # Type hint: este campo deve sempre conter texto.

    def __post_init__(self) -> None:  # Hook do dataclass executado após o __init__ gerado.
        normalizado = self.valor.strip().lower()  # Remove espaços externos e normaliza caixa.
        padrao = r"^[^\s@]+@[^\s@]+\.[^\s@]+$"  # Regra pragmática, não um parser RFC completo.
        if not re.fullmatch(padrao, normalizado):  # Impede valor sem formato básico de e-mail.
            raise ValorInvalidoError("O e-mail informado não possui um formato válido.")
        object.__setattr__(self, "valor", normalizado)  # Única escrita permitida no objeto frozen.

    def __str__(self) -> str:  # Método especial define a representação amigável como texto.
        return self.valor  # Devolve o endereço normalizado.

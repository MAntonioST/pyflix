"""Caso de uso para remover conteúdo por identificador."""

from pyflix.application.dtos.catalogo import RemoverMidiaInput, RemoverMidiaOutput
from pyflix.domain.repositories.catalogo import GravadorDeCatalogo  # Depende apenas do port de escrita.


class RemoverMidia:  # Operação isolada segue o princípio de responsabilidade única.
    """Solicita a remoção e traduz o resultado em uma saída da camada de aplicação."""

    def __init__(self, gravador: GravadorDeCatalogo) -> None:
        # A interface permite substituir memória por persistência sem editar o caso de uso.
        self._gravador = gravador  # A abstração é guardada para a execução da operação.

    def executar(self, entrada: RemoverMidiaInput) -> RemoverMidiaOutput:
        """Remove se existir e retorna False para um UUID que não estava no catálogo."""
        removida = self._gravador.remover(entrada.identificador)  # A porta define o significado do booleano.
        return RemoverMidiaOutput(removida=removida)  # DTO mantém a fronteira de saída explícita.

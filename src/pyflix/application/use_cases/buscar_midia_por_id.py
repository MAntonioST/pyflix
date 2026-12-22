"""Caso de uso que consulta uma mídia por UUID, sem conhecer o adaptador concreto."""

from pyflix.application.dtos.catalogo import BuscarMidiaInput, BuscarMidiaOutput, MidiaDTO
from pyflix.domain.repositories.catalogo import LeitorDeCatalogo  # Porta de leitura (DIP).


class BuscarMidiaPorId:  # Uma classe tem uma única responsabilidade de aplicação (SRP).
    """Orquestra a busca no catálogo e converte a entidade em DTO de saída."""

    def __init__(self, leitor: LeitorDeCatalogo) -> None:
        # O construtor recebe uma abstração; nenhuma infraestrutura é criada aqui (DIP).
        self._leitor = leitor  # A dependência fica privada e só de leitura por convenção.

    def executar(self, entrada: BuscarMidiaInput) -> BuscarMidiaOutput:
        """Busca pelo identificador e representa ausência sem exceção técnica."""
        midia = self._leitor.buscar_por_id(entrada.identificador)  # Invoca somente o contrato de leitura.
        dto = MidiaDTO.de_midia(midia) if midia is not None else None
        # Condicional preserva ausência como None e só mapeia quando há entidade.
        return BuscarMidiaOutput(midia=dto)  # Retorna DTO, não expõe repositório à interface.

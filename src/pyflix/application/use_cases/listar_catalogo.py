"""Caso de uso que apresenta todas as mídias disponíveis no catálogo."""

from pyflix.application.dtos.catalogo import ListarCatalogoOutput, MidiaDTO
from pyflix.domain.repositories.catalogo import LeitorDeCatalogo  # Porta estreita de consulta.


class ListarCatalogo:  # Classe separada torna a operação fácil de testar isoladamente.
    """Lê o catálogo e converte cada entidade para um DTO independente de framework."""

    def __init__(self, leitor: LeitorDeCatalogo) -> None:
        # Injeção por construtor facilita trocar o adaptador por banco, cache ou fake (DIP).
        self._leitor = leitor  # O caso de uso não instancia infraestrutura.

    def executar(self) -> ListarCatalogoOutput:
        """Lista conteúdo em ordem do repositório e retorna uma tupla imutável."""
        entidades = self._leitor.listar()  # A chamada usa somente o protocolo de leitura.
        itens = tuple(MidiaDTO.de_midia(midia) for midia in entidades)
        # A compreensão converte cada entidade e tuple impede alteração da coleção retornada.
        return ListarCatalogoOutput(itens=itens)  # A saída não revela a implementação de armazenamento.

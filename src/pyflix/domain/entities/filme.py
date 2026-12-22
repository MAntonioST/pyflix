"""Entidade concreta de filme."""

from uuid import UUID  # Permite reidratar o mesmo identificador ao reconstruir um filme.

from pyflix.domain.entities.midia import Midia
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa
from pyflix.domain.value_objects.duracao import Duracao


class Filme(Midia):  # Herda a interface de mídia para substituição polimórfica.
    """Filme com duração e avaliação opcional, sem lógica de transporte."""

    def __init__(
        self,
        titulo: str,
        duracao: Duracao,
        classificacao: ClassificacaoIndicativa,
        avaliacao: Avaliacao | None = None,
        *,
        identificador: UUID | None = None,
    ) -> None:
        # O construtor explicita dependências obrigatórias e usa union type para valor opcional.
        super().__init__(
            titulo=titulo,
            classificacao=classificacao,
            identificador=identificador,
        )  # Reusa validação e identidade da base.
        self.duracao = duracao  # Value object já validado; pode ser compartilhado sem risco.
        self.avaliacao = avaliacao  # None significa que o catálogo ainda não tem nota.

    @property  # Implementa a propriedade abstrata declarada em Midia.
    def tipo(self) -> str:  # O retorno permanece compatível com o contrato da superclasse.
        """Identificador do subtipo para apresentação no catálogo."""
        return "filme"  # Valor simples e estável, independente de frameworks.

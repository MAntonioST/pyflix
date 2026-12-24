"""Entidade de filme do catálogo."""

from uuid import UUID, uuid4

from pyflix.domain.entities._identity import hash_entidade, mesma_entidade
from pyflix.domain.entities._validation import normalizar_titulo
from pyflix.domain.entities.tipo_midia import TipoMidia
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa
from pyflix.domain.value_objects.duracao import Duracao


class Filme:
    """Filme com duração e avaliação opcional."""

    def __init__(
        self,
        titulo: str,
        duracao: Duracao,
        classificacao: ClassificacaoIndicativa,
        avaliacao: Avaliacao | None = None,
        *,
        identificador: UUID | None = None,
    ) -> None:
        titulo_normalizado = normalizar_titulo(titulo, "O título do filme não pode ser vazio.")
        self._titulo = titulo_normalizado
        self._duracao = duracao
        self._classificacao = classificacao
        self._avaliacao = avaliacao
        self._identificador = identificador if identificador is not None else uuid4()

    @property
    def identificador(self) -> UUID:
        """Identificador estável do filme."""
        return self._identificador

    @property
    def titulo(self) -> str:
        """Título normalizado do filme."""
        return self._titulo

    @property
    def duracao(self) -> Duracao:
        """Duração do filme."""
        return self._duracao

    @property
    def classificacao(self) -> ClassificacaoIndicativa:
        """Classificação indicativa do filme."""
        return self._classificacao

    @property
    def avaliacao(self) -> Avaliacao | None:
        """Avaliação opcional do filme."""
        return self._avaliacao

    @property
    def tipo(self) -> TipoMidia:
        """Tipo concreto de item de catálogo."""
        return TipoMidia.FILME

    def __eq__(self, outra: object) -> bool:
        return mesma_entidade(self, outra)

    def __hash__(self) -> int:
        return hash_entidade(self)

"""Entidade de episódio mantida dentro do agregado de uma série."""

from uuid import UUID, uuid4

from pyflix.domain.entities._identity import hash_entidade, mesma_entidade
from pyflix.domain.entities._validation import normalizar_titulo
from pyflix.domain.exceptions import DadoInvalidoError
from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa
from pyflix.domain.value_objects.duracao import Duracao


class Episodio:
    """Episódio identificado por temporada e número dentro da série."""

    def __init__(
        self,
        titulo: str,
        temporada: int,
        numero: int,
        duracao: Duracao,
        classificacao: ClassificacaoIndicativa,
        *,
        identificador: UUID | None = None,
    ) -> None:
        titulo_normalizado = normalizar_titulo(titulo, "O título do episódio não pode ser vazio.")
        if isinstance(temporada, bool) or not isinstance(temporada, int) or temporada <= 0:
            raise DadoInvalidoError("A temporada deve ser um inteiro maior que zero.")
        if isinstance(numero, bool) or not isinstance(numero, int) or numero <= 0:
            raise DadoInvalidoError("O número do episódio deve ser um inteiro maior que zero.")
        self._titulo = titulo_normalizado
        self._temporada = temporada
        self._numero = numero
        self._duracao = duracao
        self._classificacao = classificacao
        self._identificador = identificador if identificador is not None else uuid4()

    @property
    def identificador(self) -> UUID:
        """Identificador estável do episódio dentro do agregado."""
        return self._identificador

    @property
    def titulo(self) -> str:
        """Título normalizado do episódio."""
        return self._titulo

    @property
    def temporada(self) -> int:
        """Número positivo da temporada."""
        return self._temporada

    @property
    def numero(self) -> int:
        """Número positivo do episódio na temporada."""
        return self._numero

    @property
    def duracao(self) -> Duracao:
        """Duração do episódio."""
        return self._duracao

    @property
    def classificacao(self) -> ClassificacaoIndicativa:
        """Classificação indicativa do episódio."""
        return self._classificacao

    def __eq__(self, outra: object) -> bool:
        return mesma_entidade(self, outra)

    def __hash__(self) -> int:
        return hash_entidade(self)

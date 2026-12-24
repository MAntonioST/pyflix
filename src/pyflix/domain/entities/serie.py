"""Série como raiz do agregado que controla os próprios episódios."""

from uuid import UUID, uuid4

from pyflix.domain.entities._identity import hash_entidade, mesma_entidade
from pyflix.domain.entities._validation import normalizar_titulo
from pyflix.domain.entities.episodio import Episodio
from pyflix.domain.entities.tipo_midia import TipoMidia
from pyflix.domain.exceptions import (
    DadoInvalidoError,
    ItemNaoEncontradoError,
    RegraDeNegocioError,
)
from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa


class Serie:
    """Raiz de agregado responsável pela consistência dos episódios."""

    def __init__(
        self,
        titulo: str,
        classificacao: ClassificacaoIndicativa,
        *,
        identificador: UUID | None = None,
    ) -> None:
        titulo_normalizado = normalizar_titulo(titulo, "O título da série não pode ser vazio.")
        self._titulo = titulo_normalizado
        self._classificacao = classificacao
        self._identificador = identificador if identificador is not None else uuid4()
        self._episodios: list[Episodio] = []

    @property
    def identificador(self) -> UUID:
        """Identificador estável da série."""
        return self._identificador

    @property
    def titulo(self) -> str:
        """Título normalizado da série."""
        return self._titulo

    @property
    def classificacao(self) -> ClassificacaoIndicativa:
        """Classificação indicativa da série."""
        return self._classificacao

    @property
    def tipo(self) -> TipoMidia:
        """Tipo concreto de item de catálogo."""
        return TipoMidia.SERIE

    @property
    def episodios(self) -> tuple[Episodio, ...]:
        """Episódios em ordem crescente de temporada e número."""
        return tuple(sorted(self._episodios, key=lambda item: (item.temporada, item.numero)))

    @property
    def duracao_total_minutos(self) -> int:
        """Soma das durações de todos os episódios agregados."""
        return sum(item.duracao.minutos for item in self._episodios)

    def adicionar_episodio(self, episodio: Episodio) -> None:
        """Adiciona episódio após validar as invariantes do agregado."""
        if episodio.classificacao.idade_minima > self.classificacao.idade_minima:
            raise RegraDeNegocioError(
                "A classificação de um episódio não pode exceder a classificação da série."
            )
        chave = (episodio.temporada, episodio.numero)
        if any((item.temporada, item.numero) == chave for item in self._episodios):
            raise RegraDeNegocioError("Já existe um episódio com essa temporada e número.")
        self._episodios.append(episodio)

    def remover_episodio(self, temporada: int, numero: int) -> None:
        """Remove episódio pela posição ou lança ItemNaoEncontradoError."""
        if isinstance(temporada, bool) or not isinstance(temporada, int) or temporada <= 0:
            raise DadoInvalidoError("A temporada deve ser um inteiro maior que zero.")
        if isinstance(numero, bool) or not isinstance(numero, int) or numero <= 0:
            raise DadoInvalidoError("O número do episódio deve ser um inteiro maior que zero.")
        for indice, episodio in enumerate(self._episodios):
            if (episodio.temporada, episodio.numero) == (temporada, numero):
                del self._episodios[indice]
                return
        raise ItemNaoEncontradoError(f"Não existe episódio na temporada {temporada}, número {numero}.")

    def __eq__(self, outra: object) -> bool:
        return mesma_entidade(self, outra)

    def __hash__(self) -> int:
        return hash_entidade(self)

"""Série como Aggregate Root, responsável por manter a consistência dos episódios."""

from uuid import UUID  # UUID permite preservar a identidade da série fora do banco.

from pyflix.domain.entities.episodio import Episodio
from pyflix.domain.entities.midia import Midia
from pyflix.domain.exceptions import RegraDeNegocioError
from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa


class Serie(Midia):  # Também respeita o contrato Midia e centraliza mudanças no agregado.
    """Raiz de agregado: alterações à coleção de episódios passam por esta entidade."""

    def __init__(
        self,
        titulo: str,
        classificacao: ClassificacaoIndicativa,
        *,
        identificador: UUID | None = None,
    ) -> None:
        # A série não tem duração fixa: sua duração total depende dos episódios agregados.
        super().__init__(
            titulo=titulo,
            classificacao=classificacao,
            identificador=identificador,
        )  # Reusa invariantes e identidade comuns.
        self._episodios: list[Episodio] = []  # Lista interna só é modificada pelos métodos do agregado.

    @property  # Expõe uma visão de leitura para que chamadores não alterem a coleção diretamente.
    def episodios(self) -> tuple[Episodio, ...]:  # Tupla impede append/remove fora da raiz do agregado.
        """Episódios em ordem de inclusão, apresentados como coleção imutável."""
        return tuple(self._episodios)  # Copia para tupla para proteger a lista interna.

    @property  # Implementa o contrato abstrato de Midia.
    def tipo(self) -> str:  # Contrato retornado igual ao dos demais subtipos.
        """Identificador do tipo da mídia."""
        return "serie"  # Nome do subtipo para consulta futura no catálogo.

    @property  # A duração total é derivada, nunca duplicada como estado armazenado.
    def duracao_total_minutos(self) -> int:  # Retorna zero para séries ainda sem episódios.
        """Soma das durações de todos os episódios cadastrados."""
        return sum(episodio.duracao.minutos for episodio in self._episodios)

    def adicionar_episodio(self, episodio: Episodio) -> None:
        # Aggregate Root concentra invariantes e é o único ponto de escrita da coleção.
        if episodio.classificacao.idade_minima > self.classificacao.idade_minima:
            # Um episódio não deve exceder a faixa declarada para a série no catálogo.
            raise RegraDeNegocioError(
                "A classificação de um episódio não pode exceder a classificação da série."
            )
        chave = (episodio.temporada, episodio.numero)  # Combinação identifica episódio no agregado.
        if any((item.temporada, item.numero) == chave for item in self._episodios):
            # Evita duplicidade sem depender de banco de dados ou índice externo.
            raise RegraDeNegocioError("Já existe um episódio com essa temporada e número.")
        self._episodios.append(episodio)  # Persiste a alteração apenas após todas as validações.

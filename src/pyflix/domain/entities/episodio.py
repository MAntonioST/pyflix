"""Entidade concreta para um episódio de série."""

from uuid import UUID  # Expõe UUID como tipo sem acoplar o episódio à persistência.

from pyflix.domain.entities.midia import Midia
from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa
from pyflix.domain.value_objects.duracao import Duracao


class Episodio(Midia):  # É uma mídia concreta e pode ser usada onde Midia for esperada.
    """Episódio identificado por temporada e número dentro dela."""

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
        # A assinatura reúne estado próprio e valores compartilhados com qualquer mídia.
        super().__init__(
            titulo=titulo,
            classificacao=classificacao,
            identificador=identificador,
        )  # Aplica invariantes e identidade comum da base.
        if temporada <= 0:  # Temporadas começam em um, não em zero ou números negativos.
            raise ValueError("A temporada deve ser maior que zero.")
        if numero <= 0:  # Numeração local do episódio também começa em um.
            raise ValueError("O número do episódio deve ser maior que zero.")
        self.temporada = temporada  # Guarda parte da identidade natural do episódio.
        self.numero = numero  # Guarda a posição do episódio dentro da temporada.
        self.duracao = duracao  # Duração é reutilizada com filme por ser o mesmo value object.

    @property  # Satisfaz contrato abstrato da entidade base.
    def tipo(self) -> str:  # Mantém substituibilidade por qualquer consumidor de Midia.
        """Identificador do subtipo para o catálogo."""
        return "episodio"  # Nome em minúsculas é adequado para serialização futura.

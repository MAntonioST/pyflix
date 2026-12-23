"""Perfil de reprodução e suas permissões de classificação indicativa."""

from uuid import UUID, uuid4

from pyflix.domain.entities._identity import hash_entidade, mesma_entidade
from pyflix.domain.entities.item_catalogo import ItemCatalogo
from pyflix.domain.exceptions import DadoInvalidoError
from pyflix.domain.value_objects.classificacao_indicativa import FaixaEtaria


class Perfil:
    """Perfil associado a um usuário, com política opcional de conteúdo infantil."""

    LIMITE_INFANTIL = FaixaEtaria.DEZ

    def __init__(
        self,
        nome: str,
        infantil: bool = False,
        *,
        identificador: UUID | None = None,
    ) -> None:
        nome_normalizado = nome.strip()
        if not nome_normalizado:
            raise DadoInvalidoError("O nome do perfil não pode ser vazio.")
        self._nome = nome_normalizado
        self._infantil = infantil
        self._identificador = identificador if identificador is not None else uuid4()

    @property
    def identificador(self) -> UUID:
        """Identificador estável do perfil."""
        return self._identificador

    @property
    def nome(self) -> str:
        """Nome normalizado do perfil."""
        return self._nome

    @property
    def infantil(self) -> bool:
        """Indica se o perfil aplica limite de classificação infantil."""
        return self._infantil

    def pode_assistir(self, item: ItemCatalogo) -> bool:
        """Verifica se o perfil pode assistir ao item segundo sua classificação."""
        if not self.infantil:
            return True
        return item.classificacao.permite_idade_maxima(self.LIMITE_INFANTIL)

    def __eq__(self, outra: object) -> bool:
        return mesma_entidade(self, outra)

    def __hash__(self) -> int:
        return hash_entidade(self)

"""Entidade de usuário que administra os próprios perfis."""

from uuid import UUID, uuid4

from pyflix.domain.entities._identity import hash_entidade, mesma_entidade
from pyflix.domain.entities.perfil import Perfil
from pyflix.domain.exceptions import DadoInvalidoError, RegraDeNegocioError
from pyflix.domain.value_objects.email import Email


class Usuario:
    """Usuário com e-mail validado e até cinco perfis."""

    LIMITE_PERFIS = 5

    def __init__(self, nome: str, email: Email, *, identificador: UUID | None = None) -> None:
        nome_normalizado = nome.strip()
        if not nome_normalizado:
            raise DadoInvalidoError("O nome do usuário não pode ser vazio.")
        self._nome = nome_normalizado
        self._email = email
        self._identificador = identificador if identificador is not None else uuid4()
        self._perfis: list[Perfil] = []

    @property
    def identificador(self) -> UUID:
        """Identificador estável do usuário."""
        return self._identificador

    @property
    def nome(self) -> str:
        """Nome normalizado do usuário."""
        return self._nome

    @property
    def email(self) -> Email:
        """Endereço de e-mail validado do usuário."""
        return self._email

    @property
    def perfis(self) -> tuple[Perfil, ...]:
        """Perfis associados ao usuário em uma tupla imutável."""
        return tuple(self._perfis)

    def adicionar_perfil(self, perfil: Perfil) -> None:
        """Adiciona perfil se o limite e a unicidade de nome forem respeitados."""
        if len(self._perfis) >= self.LIMITE_PERFIS:
            raise RegraDeNegocioError(f"Um usuário não pode ter mais de {self.LIMITE_PERFIS} perfis.")
        if any(item.nome.casefold() == perfil.nome.casefold() for item in self._perfis):
            raise RegraDeNegocioError("Já existe um perfil com esse nome para o usuário.")
        self._perfis.append(perfil)

    def remover_perfil(self, nome: str) -> None:
        """Remove perfil pelo nome normalizado ou lança erro de regra de negócio."""
        nome_busca = nome.strip().casefold()
        for indice, perfil in enumerate(self._perfis):
            if perfil.nome.casefold() == nome_busca:
                del self._perfis[indice]
                return
        raise RegraDeNegocioError("Não existe perfil com esse nome para o usuário.")

    def __eq__(self, outra: object) -> bool:
        return mesma_entidade(self, outra)

    def __hash__(self) -> int:
        return hash_entidade(self)

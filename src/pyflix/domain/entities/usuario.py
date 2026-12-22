"""Entidade de usuário, responsável por administrar seus perfis."""

from pyflix.domain.entities.perfil import Perfil
from pyflix.domain.exceptions import RegraDeNegocioError
from pyflix.domain.value_objects.email import Email


class Usuario:  # Entidade tem identidade própria e controla coleção mutável de perfis.
    """Usuário com e-mail validado e até cinco perfis associados."""

    LIMITE_PERFIS = 5  # Regra de negócio centralizada para facilitar mudança futura.

    def __init__(self, nome: str, email: Email) -> None:
        # A entidade recebe Email validado, sem repetir regra de formato no construtor.
        nome_normalizado = nome.strip()  # Remove espaços acidentais, mantendo o nome original.
        if not nome_normalizado:  # Usuário precisa de um nome não vazio para identificação.
            raise ValueError("O nome do usuário não pode ser vazio.")
        self.nome = nome_normalizado  # Estado público simples; a API não faz parte do domínio.
        self.email = email  # O objeto imutável garante que o e-mail continue válido.
        self._perfis: list[Perfil] = []  # Coleção privada, gerida pelos métodos da entidade.

    @property  # Fornece leitura sem expor operação de escrita na lista original.
    def perfis(self) -> tuple[Perfil, ...]:  # Tupla torna explícita a intenção de leitura.
        """Perfis associados ao usuário em uma visão imutável da coleção."""
        return tuple(self._perfis)  # Cópia evita alterações laterais por quem consome a entidade.

    def adicionar_perfil(self, perfil: Perfil) -> None:
        # Método de domínio faz cumprir limite e unicidade antes de mudar o estado.
        if len(self._perfis) >= self.LIMITE_PERFIS:  # Valida o limite máximo solicitado.
            raise RegraDeNegocioError("Um usuário não pode ter mais de cinco perfis.")
        if any(item.nome.casefold() == perfil.nome.casefold() for item in self._perfis):
            # casefold compara nomes sem distinção de maiúsculas, inclusive casos Unicode.
            raise RegraDeNegocioError("Já existe um perfil com esse nome para o usuário.")
        self._perfis.append(perfil)  # Estado é atualizado somente quando todas as regras passam.

    def remover_perfil(self, nome: str) -> None:
        # Remoção por nome oferece uma operação de negócio, não acesso direto à lista.
        nome_busca = nome.strip().casefold()  # Normaliza a busca para comparação consistente.
        for indice, perfil in enumerate(self._perfis):  # enumerate fornece índice e entidade.
            if perfil.nome.casefold() == nome_busca:  # Compara ignorando diferenças de caixa.
                del self._perfis[indice]  # Remove somente o perfil encontrado.
                return  # Encerra após sucesso, preservando a regra de um único resultado.
        raise RegraDeNegocioError("Não existe perfil com esse nome para o usuário.")

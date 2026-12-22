"""Perfil de reprodução e suas permissões de classificação indicativa."""

from pyflix.domain.entities.midia import Midia
from pyflix.domain.value_objects.classificacao_indicativa import FaixaEtaria


class Perfil:  # Classe de entidade: identidade e comportamento são mais importantes que igualdade.
    """Perfil associado a um usuário; perfil infantil tem limite etário de dez anos."""

    LIMITE_INFANTIL = FaixaEtaria.DEZ  # Constante de domínio usada para autorização de conteúdo.

    def __init__(self, nome: str, infantil: bool = False) -> None:
        # Parâmetros simples formam o estado inicial da entidade.
        nome_normalizado = nome.strip()  # Normaliza texto sem alterar capitalização escolhida.
        if not nome_normalizado:  # Evita perfis sem nome legível.
            raise ValueError("O nome do perfil não pode ser vazio.")
        self.nome = nome_normalizado  # Nome exibido na interface futura.
        self.infantil = infantil  # Booleano define política de classificação indicativa.

    def pode_assistir(self, midia: Midia) -> bool:
        # A dependência é a abstração Midia, não Filme ou Episodio: princípio DIP/LSP.
        if not self.infantil:  # Perfil adulto não recebe bloqueio etário nesta fase.
            return True  # Autorização é simples e explícita.
        return midia.classificacao.permite_idade_maxima(self.LIMITE_INFANTIL)
        # Perfil infantil aceita apenas conteúdo Livre ou classificado para 10 anos.

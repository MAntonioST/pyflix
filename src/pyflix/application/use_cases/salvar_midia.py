"""Caso de uso para incluir ou atualizar uma mídia no catálogo."""

from pyflix.application.dtos.catalogo import SalvarMidiaInput, SalvarMidiaOutput
from pyflix.domain.repositories.catalogo import GravadorDeCatalogo  # Porta de escrita segregada.


class SalvarMidia:  # Responsabilidade única: delegar uma gravação válida ao port.
    """Grava uma entidade validada pelo domínio usando qualquer adaptador compatível."""

    def __init__(self, gravador: GravadorDeCatalogo) -> None:
        # Receber uma interface em vez de uma classe concreta aplica inversão de dependência.
        self._gravador = gravador  # O caso de uso não sabe se o destino é memória ou banco.

    def executar(self, entrada: SalvarMidiaInput) -> SalvarMidiaOutput:
        """Solicita a gravação e devolve o identificador estável da entidade."""
        self._gravador.salvar(entrada.midia)  # Regra de domínio já foi aplicada ao construir a mídia.
        return SalvarMidiaOutput(identificador=entrada.midia.identificador)
        # A entidade carrega UUID desde a Fase 2; o repositório não precisa inventar identidade.

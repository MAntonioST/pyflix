"""Interfaces segregadas para operações de leitura e escrita do catálogo."""

from typing import Protocol  # Protocol permite duck typing estrutural sem herança obrigatória.
from uuid import UUID  # Identificadores não dependem de uma estratégia concreta de banco.

from pyflix.domain.entities.midia import Midia


class LeitorDeCatalogo(Protocol):  # Interface estreita segue Interface Segregation Principle.
    """Contrato somente de leitura para casos de uso que consultam o catálogo."""

    def buscar_por_id(self, identificador: UUID) -> Midia | None:
        # None representa ausência sem acoplar o contrato a exceções do banco.
        ...  # Ellipsis marca método abstrato estrutural sem implementação concreta.

    def listar(self) -> list[Midia]:
        # Um consumidor que só lista não precisa conhecer métodos de escrita.
        ...  # Implementação será fornecida por um adaptador de infraestrutura.


class GravadorDeCatalogo(Protocol):  # Outro contrato pequeno evita um repositório monolítico.
    """Contrato somente de escrita para casos de uso que alteram o catálogo."""

    def salvar(self, midia: Midia) -> None:
        # Recebe abstração Midia para manter substituibilidade entre tipos concretos.
        ...  # O adaptador define persistência sem contaminar o domínio.

    def remover(self, identificador: UUID) -> bool:
        # Retorna sucesso/ausência sem revelar detalhes de implementação persistente.
        ...  # O chamador depende do contrato, não de SQLAlchemy ou SQLite.

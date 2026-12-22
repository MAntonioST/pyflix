"""Adaptador de catálogo em memória que implementa os ports do domínio."""

from uuid import UUID  # Tipagem uniforme com a identidade definida na entidade Midia.

from pyflix.domain.entities.midia import Midia  # O catálogo armazena qualquer subtipo válido.


class CatalogoEmMemoria:  # Duck typing satisfaz Protocols sem herança ou acoplamento nominal.
    """Implementação simples para testes e execução local, sem dependências externas."""

    def __init__(self) -> None:
        # Dicionário oferece busca média O(1) e mantém ordem de inserção no Python moderno.
        self._itens: dict[UUID, Midia] = {}  # UUID é a chave e Midia é o valor polimórfico.

    def buscar_por_id(self, identificador: UUID) -> Midia | None:
        """Retorna a mídia encontrada ou None, conforme o contrato de leitura."""
        return self._itens.get(identificador)  # dict.get evita KeyError para ausência esperada.

    def listar(self) -> list[Midia]:
        """Devolve uma nova lista para que chamadores não alterem o dicionário interno."""
        return list(self._itens.values())  # Cópia rasa protege a coleção sem duplicar entidades.

    def salvar(self, midia: Midia) -> None:
        """Insere ou substitui mídia pelo UUID, comportamento de upsert em memória."""
        self._itens[midia.identificador] = midia  # A mesma identidade atualiza o mesmo registro.

    def remover(self, identificador: UUID) -> bool:
        """Remove e informa se havia registro para o UUID solicitado."""
        removida = self._itens.pop(identificador, None)  # default None transforma ausência em resultado.
        return removida is not None  # Booleano expõe resultado sem lançar erro de armazenamento.

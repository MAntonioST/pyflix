"""Abstração comum de conteúdo, sem dependência de framework ou persistência."""

from abc import ABC, abstractmethod  # ABC documenta contratos que subclasses devem cumprir.
from uuid import UUID, uuid4  # UUID oferece identidade estável sem acoplar a entidade ao banco.

from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa


class Midia(ABC):  # Classe abstrata define um contrato para o polimorfismo (Liskov).
    """Base para qualquer título que possa ser listado e filtrado no catálogo."""

    def __init__(
        self,
        titulo: str,
        classificacao: ClassificacaoIndicativa,
        identificador: UUID | None = None,
    ) -> None:
        # Inicializador compartilhado centraliza as invariantes comuns às subclasses.
        titulo_normalizado = titulo.strip()  # Remove espaços acidentais nas extremidades.
        if not titulo_normalizado:  # Uma mídia sem título não identifica conteúdo algum.
            raise ValueError("O título da mídia não pode ser vazio.")
        self._titulo = titulo_normalizado  # Atributo protegido evita expor mutação pública casual.
        self._classificacao = classificacao  # Mantém value object validado no estado da entidade.
        self._identificador = identificador if identificador is not None else uuid4()
        # Identidade vem de UUID padrão, mas pode ser restaurada ao reconstruir a entidade.

    @property  # Decorator expõe identidade sem permitir sua troca acidental.
    def identificador(self) -> UUID:
        """Identificador único da mídia usado pelos casos de uso e repositórios."""
        return self._identificador  # Um UUID não depende de uma sequência do banco de dados.

    @property  # Decorator transforma método em atributo somente leitura.
    def titulo(self) -> str:  # Type hint declara o tipo retornado pelo accessor.
        """Título já normalizado do conteúdo."""
        return self._titulo  # Subclasses herdam comportamento idêntico.

    @property  # A propriedade também permite acessar classificação sem setter.
    def classificacao(self) -> ClassificacaoIndicativa:
        """Classificação indicativa do conteúdo."""
        return self._classificacao  # Retorna objeto-valor imutável.

    @property  # Propriedade abstrata define uma obrigação para cada subtipo concreto.
    @abstractmethod  # Decorator faz ABC impedir instanciação sem implementação de tipo.
    def tipo(self) -> str:
        """Nome estável do tipo de conteúdo, implementado por cada subtipo."""
        raise NotImplementedError  # Falha explícita se uma subclasse violar o contrato.

"""DTOs da aplicação para entrada e saída dos casos de uso do catálogo."""

from dataclasses import dataclass  # Gera init/eq; frozen impede alterações após a validação.
from decimal import Decimal  # Preserva notas decimais sem conversões imprecisas para float.
from uuid import UUID  # Identificadores são portáveis entre adaptadores de persistência.

from pyflix.domain.entities.episodio import Episodio  # Usado para mapear dados específicos do episódio.
from pyflix.domain.entities.filme import Filme  # Usado para mapear duração e nota de um filme.
from pyflix.domain.entities.midia import Midia  # Contrato base mantém o mapeamento polimórfico.
from pyflix.domain.entities.serie import Serie  # Usado para mapear os dados agregados da série.


@dataclass(frozen=True, slots=True)  # Imutabilidade evita que uma resposta mude depois de criada.
class BuscarMidiaInput:
    """Entrada tipada para buscar uma mídia pelo identificador único."""

    identificador: UUID  # UUID impede que o caso de uso dependa de IDs específicos de banco.


@dataclass(frozen=True, slots=True)  # DTOs congelados funcionam como mensagens de dados estáveis.
class SalvarMidiaInput:
    """Entrada de escrita que carrega uma entidade de domínio já validada."""

    midia: Midia  # A aplicação recebe a abstração, não um subtipo ou objeto de ORM.


@dataclass(frozen=True, slots=True)  # A entrada é uma mensagem imutável para o caso de uso.
class RemoverMidiaInput:
    """Entrada para solicitar a remoção de uma mídia pelo identificador."""

    identificador: UUID  # O identificador não revela detalhes de armazenamento.


@dataclass(frozen=True, slots=True)  # Resposta independente de HTTP, JSON ou SQLAlchemy.
class MidiaDTO:
    """Representação imutável e independente de framework para exibir uma mídia."""

    identificador: UUID  # Identidade da entidade usada em futuras chamadas de aplicação.
    titulo: str  # Texto já normalizado pela entidade do domínio.
    tipo: str  # Tipo polimórfico definido pelo contrato Midia.
    classificacao_idade_minima: int  # Primitivo facilita serialização pela camada de interface.
    duracao_minutos: int | None = None  # None representa mídia sem duração única, como série.
    avaliacao: Decimal | None = None  # Decimal preserva a precisão original quando disponível.
    temporada: int | None = None  # Preenchido somente para um episódio.
    numero_episodio: int | None = None  # Preenchido somente para um episódio.
    quantidade_episodios: int | None = None  # Preenchido somente para uma série.

    @classmethod  # Decorator cria um construtor alternativo sem exigir uma instância prévia.
    def de_midia(cls, midia: Midia) -> "MidiaDTO":
        """Converte entidade de domínio em DTO sem importar detalhes de apresentação."""
        duracao_minutos: int | None = None  # Valor padrão para tipos sem duração própria.
        avaliacao: Decimal | None = None  # Valor padrão para tipos sem avaliação disponível.
        temporada: int | None = None  # Valor padrão para itens que não são episódios.
        numero_episodio: int | None = None  # Valor padrão para itens que não são episódios.
        quantidade_episodios: int | None = None  # Valor padrão para itens que não são séries.

        if isinstance(midia, Filme):  # isinstance seleciona campos sem quebrar o polimorfismo.
            duracao_minutos = midia.duracao.minutos  # Expõe somente o valor primitivo ao consumidor.
            avaliacao = midia.avaliacao.valor if midia.avaliacao is not None else None
            # A expressão condicional evita acessar valor quando a avaliação ainda não existe.
        elif isinstance(midia, Episodio):  # O segundo ramo trata a variação própria do episódio.
            duracao_minutos = midia.duracao.minutos  # Episódios têm duração individual.
            temporada = midia.temporada  # Números simples são mais fáceis de transportar.
            numero_episodio = midia.numero  # O DTO não expõe a entidade inteira do domínio.
        elif isinstance(midia, Serie):  # Série é raiz de agregado com coleção de episódios.
            duracao_minutos = midia.duracao_total_minutos  # Usa valor calculado pelo agregado.
            quantidade_episodios = len(midia.episodios)  # Expõe uma contagem, não a lista mutável.
        # Outros subtipos futuros ainda retornam os campos comuns por serem Midia (LSP).

        return cls(  # A fábrica mantém a conversão consistente em todos os casos de uso.
            identificador=midia.identificador,  # A entidade é dona de sua identidade estável.
            titulo=midia.titulo,  # Propriedade normalizada e somente de leitura.
            tipo=midia.tipo,  # Chamada polimórfica respeita o contrato abstrato.
            classificacao_idade_minima=midia.classificacao.idade_minima.value,
            duracao_minutos=duracao_minutos,  # Campo opcional documenta a ausência de duração.
            avaliacao=avaliacao,  # Mantém Decimal sem conversão para ponto flutuante binário.
            temporada=temporada,  # Campo opcional para episódios.
            numero_episodio=numero_episodio,  # Campo opcional para episódios.
            quantidade_episodios=quantidade_episodios,  # Campo opcional para séries.
        )


@dataclass(frozen=True, slots=True)  # A lista é congelada como tupla para impedir mutação externa.
class BuscarMidiaOutput:
    """Resposta de busca; mídia None significa que o catálogo não encontrou o identificador."""

    midia: MidiaDTO | None  # Optional é representado com a união moderna de tipos do Python.


@dataclass(frozen=True, slots=True)  # A saída comunica um valor sem acoplar a camada a um banco.
class SalvarMidiaOutput:
    """Resposta da gravação com o UUID definitivo da entidade salva."""

    identificador: UUID  # Pode ser usado imediatamente para buscar a mídia salva.


@dataclass(frozen=True, slots=True)  # Um booleano tipado descreve o resultado da remoção.
class RemoverMidiaOutput:
    """Resposta da remoção, distinguindo registro encontrado de identificador ausente."""

    removida: bool  # True indica remoção; False indica que não existia registro com esse UUID.


@dataclass(frozen=True, slots=True)  # Tupla torna a coleção retornada explicitamente somente leitura.
class ListarCatalogoOutput:
    """Resposta de listagem do catálogo em uma coleção imutável de DTOs."""

    itens: tuple[MidiaDTO, ...]  # A camada de interface poderá escolher como serializar os itens.

"""Testes unitários dos casos de uso e do adaptador em memória."""

from decimal import Decimal  # As avaliações do domínio usam Decimal para conservar precisão.
from uuid import UUID, uuid4  # UUID permite verificar identidade e comportamento de reidratação.

from pyflix.application.dtos.catalogo import (
    BuscarMidiaInput,
    MidiaDTO,
    RemoverMidiaInput,
    SalvarMidiaInput,
)
from pyflix.application.use_cases.buscar_midia_por_id import BuscarMidiaPorId
from pyflix.application.use_cases.listar_catalogo import ListarCatalogo
from pyflix.application.use_cases.remover_midia import RemoverMidia
from pyflix.application.use_cases.salvar_midia import SalvarMidia
from pyflix.domain.entities.episodio import Episodio
from pyflix.domain.entities.filme import Filme
from pyflix.domain.entities.midia import Midia
from pyflix.domain.entities.serie import Serie
from pyflix.domain.repositories.catalogo import GravadorDeCatalogo, LeitorDeCatalogo
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import (
    ClassificacaoIndicativa,
    FaixaEtaria,
)
from pyflix.domain.value_objects.duracao import Duracao
from pyflix.infrastructure.repositories.catalogo_em_memoria import CatalogoEmMemoria


def criar_classificacao(faixa: FaixaEtaria = FaixaEtaria.LIVRE) -> ClassificacaoIndicativa:
    # Fábrica de teste evita repetir a construção do mesmo objeto-valor validado.
    return ClassificacaoIndicativa(faixa)  # FaixaEtaria limita o conjunto de valores aceitos.


def criar_filme(titulo: str = "Filme de teste", identificador: UUID | None = None) -> Filme:
    # Helper produz filme válido e aceita ID determinístico quando o teste precisa dele.
    return Filme(  # O construtor de entidade executa as regras comuns do domínio.
        titulo=titulo,  # Argumento nomeado explica claramente cada valor de teste.
        duracao=Duracao(100),  # Duração positiva é fornecida como value object.
        classificacao=criar_classificacao(),  # Classificação é sempre validada antes do uso.
        avaliacao=Avaliacao(Decimal("8.50")),  # Decimal evita números binários imprecisos.
        identificador=identificador,  # None gera UUID automaticamente; UUID explícito é preservado.
    )


def test_catalogo_em_memoria_satisfaz_os_protocolos_segregados() -> None:
    # Arrange: a mesma implementação concreta possui operações de leitura e de escrita.
    catalogo = CatalogoEmMemoria()  # Instância independente não depende de banco ou framework.
    leitor: LeitorDeCatalogo = catalogo  # Atribuição valida estruturalmente o protocolo de leitura.
    gravador: GravadorDeCatalogo = catalogo  # Atribuição valida estruturalmente o protocolo de escrita.
    midia = criar_filme()  # Identidade é criada pela entidade ao ser construída.
    # Act: a porta de escrita adiciona a mídia e a porta de leitura a recupera.
    gravador.salvar(midia)  # A variável tipada pelo protocolo só expõe operações de escrita.
    encontrada = leitor.buscar_por_id(midia.identificador)  # Consulta usa exclusivamente o ID.
    # Assert: duck typing permite usar o adaptador em qualquer caso de uso compatível.
    assert encontrada is midia  # O adaptador devolve a mesma entidade armazenada.
    assert leitor.listar() == [midia]  # A listagem preserva a ordem de inserção.


def test_catalogo_lista_vazio_e_lida_com_identificador_ausente() -> None:
    # Arrange: catálogo sem mídias representa uma instalação inicial vazia.
    catalogo = CatalogoEmMemoria()  # A coleção interna começa vazia.
    # Assert: operações de leitura tratam vazio e ausência sem exceções.
    assert catalogo.listar() == []  # Retorna coleção nova, vazia e mutável apenas para o chamador.
    assert catalogo.buscar_por_id(uuid4()) is None  # get retorna None quando a chave não existe.


def test_catalogo_atualiza_registro_com_o_mesmo_identificador() -> None:
    # Arrange: duas versões de uma entidade compartilham UUID, como numa atualização.
    identificador = uuid4()  # Gera uma identidade estável fora da infraestrutura.
    primeira = criar_filme("Título antigo", identificador)  # Reidratação permite ID já conhecido.
    atualizada = criar_filme("Título novo", identificador)  # Mesma chave substitui a versão anterior.
    catalogo = CatalogoEmMemoria()  # Repositório isolado deixa o teste determinístico.
    # Act: salvar duas vezes com a mesma chave aplica semântica de substituição.
    catalogo.salvar(primeira)  # A primeira chamada insere o registro.
    catalogo.salvar(atualizada)  # A segunda chamada atualiza aquele mesmo registro.
    # Assert: não há duplicata e a versão mais recente fica acessível.
    assert catalogo.listar() == [atualizada]  # A quantidade permanece um.
    assert catalogo.buscar_por_id(identificador) is atualizada  # A consulta devolve a versão nova.


def test_caso_de_uso_salva_e_busca_midia_convertendo_para_dto() -> None:
    # Arrange: injeta um adaptador concreto via abstração nos casos de uso.
    catalogo = CatalogoEmMemoria()  # O objeto atende estruturalmente ambos os Protocols.
    midia = criar_filme()  # O filme já contém UUID e valores de domínio validados.
    salvar = SalvarMidia(catalogo)  # Injeção pelo construtor aplica Dependency Inversion.
    buscar = BuscarMidiaPorId(catalogo)  # Outro caso de uso pode receber o mesmo port.
    # Act: grava a entidade e busca de volta por meio da fronteira de aplicação.
    saida_salvar = salvar.executar(SalvarMidiaInput(midia=midia))  # Entrada DTO é imutável.
    saida_buscar = buscar.executar(BuscarMidiaInput(identificador=saida_salvar.identificador))
    # Assert: a saída contém dados simples, não expõe o objeto de persistência.
    assert saida_salvar.identificador == midia.identificador  # Salvar conserva o UUID do domínio.
    assert saida_buscar.midia is not None  # A busca existente produz uma representação DTO.
    assert saida_buscar.midia.titulo == "Filme de teste"  # A propriedade normalizada atravessa a fronteira.
    assert saida_buscar.midia.tipo == "filme"  # A conversão preserva o tipo concreto.
    assert saida_buscar.midia.duracao_minutos == 100  # Duração foi convertida para um tipo primitivo.
    assert saida_buscar.midia.avaliacao == Decimal("8.50")  # Nota mantém precisão decimal.


def test_caso_de_uso_busca_retorna_none_quando_midia_nao_existe() -> None:
    # Arrange: caso de uso recebe um catálogo vazio pelo contrato de leitura.
    buscar = BuscarMidiaPorId(CatalogoEmMemoria())  # Nenhum banco é necessário para este cenário.
    # Act: busca UUID ainda não registrado.
    entrada = BuscarMidiaInput(identificador=uuid4())  # A entrada usa um UUID ainda desconhecido.
    saida = buscar.executar(entrada)  # A consulta é válida mesmo sem resultado.
    # Assert: ausência esperada é representada com None dentro do DTO de saída.
    assert saida.midia is None  # A camada HTTP poderá escolher seu status sem alterar a aplicação.


def test_caso_de_uso_lista_filme_episodio_e_serie_com_campos_especificos() -> None:
    # Arrange: monta exemplares de cada subtipo suportado pelo catálogo.
    filme = criar_filme("Filme")  # Filme tem duração e avaliação opcionais.
    episodio = Episodio(  # Episódio expõe posição e duração próprias.
        titulo="Piloto",  # Nome do episódio.
        temporada=1,  # Temporada positiva segundo a regra do domínio.
        numero=2,  # Número positivo dentro da temporada.
        duracao=Duracao(45),  # Episódio possui duração individual.
        classificacao=criar_classificacao(FaixaEtaria.DEZ),  # Classificação validada por enum.
    )
    serie = Serie("Série", criar_classificacao(FaixaEtaria.DEZ))  # Série é Aggregate Root.
    serie.adicionar_episodio(  # A coleção só é alterada pela operação da raiz do agregado.
        Episodio("Episódio da série", 1, 1, Duracao(30), criar_classificacao())
    )
    catalogo = CatalogoEmMemoria()  # Um repositório aceita qualquer subtipo de Midia (LSP).
    for midia in (filme, episodio, serie):  # Iteração evita repetir a mesma chamada de gravação.
        catalogo.salvar(midia)  # Implementação usa UUID herdado da entidade base.
    listar = ListarCatalogo(catalogo)  # O caso de uso conhece apenas LeitorDeCatalogo.
    # Act: lista os itens e converte cada subtipo para um DTO genérico.
    saida = listar.executar()  # A saída representa coleção como tupla imutável.
    # Assert: campos comuns e dados opcionais respeitam o tipo concreto.
    assert tuple(item.tipo for item in saida.itens) == ("filme", "episodio", "serie")
    dto_filme, dto_episodio, dto_serie = saida.itens  # Desempacotamento deixa cada asserção explícita.
    assert dto_filme.avaliacao == Decimal("8.50")  # Filme preserva a avaliação original.
    assert dto_episodio.temporada == 1  # Episódio inclui sua temporada.
    assert dto_episodio.numero_episodio == 2  # Episódio inclui sua posição.
    assert dto_episodio.duracao_minutos == 45  # Duração é individual para episódio.
    assert dto_serie.quantidade_episodios == 1  # Série expõe quantidade sem sua lista mutável.
    assert dto_serie.duracao_minutos == 30  # Série usa soma calculada pelo agregado.


def test_caso_de_uso_remove_midia_existente_ou_ausente() -> None:
    # Arrange: prepara repositório e caso de uso que depende somente de escrita.
    catalogo = CatalogoEmMemoria()  # Implementa o port GravadorDeCatalogo.
    midia = criar_filme()  # Conteúdo será removido uma vez.
    catalogo.salvar(midia)  # Estado inicial torna a primeira remoção bem-sucedida.
    remover = RemoverMidia(catalogo)  # Injeção permite trocar o adaptador sem editar o caso de uso.
    # Act: remove primeiro ID existente e depois repete com o mesmo UUID.
    primeira = remover.executar(RemoverMidiaInput(identificador=midia.identificador))
    segunda = remover.executar(RemoverMidiaInput(identificador=midia.identificador))
    # Assert: resultado diferencia remoção real de um ID que já não existe.
    assert primeira.removida is True  # Registro encontrado foi excluído.
    assert segunda.removida is False  # Ausência é um resultado de negócio normal, não exceção.


def test_midia_dto_preserva_campos_comuns_de_subtipo_futuro() -> None:
    # Classe local representa extensão futura válida que implementa o contrato Midia.
    class MidiaEspecial(Midia):  # Herança satisfaz o contrato abstrato definido pelo domínio.
        """Subtipo de teste para verificar o ramo genérico do mapper."""

        @property  # Decorator implementa a propriedade abstrata exigida pela classe base.
        def tipo(self) -> str:  # Type hint mantém a assinatura compatível com Midia.
            """Identificador específico do subtipo de teste."""
            return "especial"  # Valor concreto demonstra substituição sem editar o mapper.

    # Arrange: cria a nova mídia com uma faixa válida, sem exigir ramo específico no DTO.
    midia = MidiaEspecial("Especial", criar_classificacao(FaixaEtaria.DOZE))
    # Act: conversão genérica deve trabalhar apenas com o contrato da classe-base.
    dto = MidiaDTO.de_midia(midia)  # A ausência de dados específicos conserva os defaults None.
    # Assert: campos comuns são acessíveis e campos exclusivos permanecem ausentes.
    assert dto.titulo == "Especial"  # Campo comum vem da propriedade da entidade.
    assert dto.tipo == "especial"  # Chamada dinâmica honra o polimorfismo.
    assert dto.classificacao_idade_minima == 12  # Enum é convertido para inteiro simples.
    assert dto.duracao_minutos is None  # Subtipo não declarou uma duração específica.
    assert dto.temporada is None  # Subtipo não é um episódio.
    assert dto.quantidade_episodios is None  # Subtipo não é uma série.


def test_entidade_preserva_uuid_fornecido_na_reidratação() -> None:
    # Arrange: identidade conhecida pode vir de um repositório futuro durante reidratação.
    identificador = UUID("12345678-1234-5678-1234-567812345678")  # UUID determinístico para assert.
    # Act: o construtor aceita identidade por argumento nomeado opcional.
    filme = criar_filme(identificador=identificador)  # A entidade não cria um UUID substituto.
    # Assert: o valor permanece idêntico ao recebido e pronto para localizar no catálogo.
    assert filme.identificador == identificador  # Confirma a estabilidade entre reconstruções.

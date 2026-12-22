"""Testes unitários das entidades e das regras de negócio centrais."""

from decimal import Decimal  # Fornece nota com o tipo exato declarado pelo domínio.

import pytest  # Usado para validar exceções do domínio.

from pyflix.domain.entities.episodio import Episodio
from pyflix.domain.entities.filme import Filme
from pyflix.domain.entities.midia import Midia
from pyflix.domain.entities.perfil import Perfil
from pyflix.domain.entities.serie import Serie
from pyflix.domain.entities.usuario import Usuario
from pyflix.domain.exceptions import RegraDeNegocioError
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import (
    ClassificacaoIndicativa,
    FaixaEtaria,
)
from pyflix.domain.value_objects.duracao import Duracao
from pyflix.domain.value_objects.email import Email


def classificacao(faixa: FaixaEtaria) -> ClassificacaoIndicativa:
    # Helper reduz repetição e ainda cria instâncias validadas do objeto-valor.
    return ClassificacaoIndicativa(faixa)


def test_filme_implementa_contrato_midia_e_conserva_dados() -> None:
    # Arrange: prepara um filme com todos os seus valores associados.
    filme = Filme(
        titulo="  O Exemplo  ",
        duracao=Duracao(100),
        classificacao=classificacao(FaixaEtaria.DEZ),
        avaliacao=Avaliacao(Decimal("9")),
    )
    # Assert: o título é normalizado e a mídia pode ser tratada via abstração.
    assert filme.titulo == "O Exemplo"
    assert isinstance(filme, Midia)
    assert filme.tipo == "filme"
    assert filme.duracao.minutos == 100
    assert filme.avaliacao is not None
    assert filme.avaliacao.valor == Decimal("9")


def test_midia_abstrata_nao_pode_ser_instanciada() -> None:
    # Assert: ABC impede classe incompleta de ser instanciada por acidente.
    with pytest.raises(TypeError):
        # Act: Midia não implementa seu membro abstrato tipo.
        Midia("Título", classificacao(FaixaEtaria.LIVRE))  # type: ignore[abstract]


def test_midia_rejeita_titulo_vazio() -> None:
    # Assert: entidade base protege a invariante comum de título não vazio.
    with pytest.raises(ValueError, match="título"):
        # Act: filme herda validação de título da classe-base.
        Filme("   ", Duracao(90), classificacao(FaixaEtaria.LIVRE))


def test_episodio_valida_numero_e_temporada() -> None:
    # Arrange: monta episódio válido para a primeira temporada.
    episodio = Episodio("Piloto", 1, 1, Duracao(42), classificacao(FaixaEtaria.LIVRE))
    # Assert: a entidade é mídia concreta e carrega posição e duração.
    assert episodio.tipo == "episodio"
    assert episodio.temporada == 1
    assert episodio.numero == 1
    assert episodio.duracao.minutos == 42
    # Assert: os campos de numeração precisam ser positivos.
    with pytest.raises(ValueError, match="temporada"):
        # Act: temporada zero viola regra de domínio.
        Episodio("Inválido", 0, 1, Duracao(30), classificacao(FaixaEtaria.LIVRE))
    with pytest.raises(ValueError, match="número"):
        # Act: número zero viola regra de domínio.
        Episodio("Inválido", 1, 0, Duracao(30), classificacao(FaixaEtaria.LIVRE))


def test_serie_agrega_episodios_sem_expor_lista_mutavel() -> None:
    # Arrange: cria raiz do agregado e adiciona dois episódios em temporadas diferentes.
    serie = Serie("Série de teste", classificacao(FaixaEtaria.DEZ))
    primeiro = Episodio("Piloto", 1, 1, Duracao(40), classificacao(FaixaEtaria.LIVRE))
    segundo = Episodio("Retorno", 2, 1, Duracao(50), classificacao(FaixaEtaria.DEZ))
    # Act: toda escrita passa pelo método de negócio da raiz de agregado.
    serie.adicionar_episodio(primeiro)
    serie.adicionar_episodio(segundo)
    # Assert: leitura usa tupla imutável e duração agregada é derivada.
    assert serie.tipo == "serie"
    assert serie.episodios == (primeiro, segundo)
    assert serie.duracao_total_minutos == 90
    assert isinstance(serie, Midia)


def test_serie_rejeita_episodio_duplicado() -> None:
    # Arrange: agrega um episódio com uma posição natural específica.
    serie = Serie("Série", classificacao(FaixaEtaria.DEZ))
    serie.adicionar_episodio(Episodio("Piloto", 1, 1, Duracao(40), classificacao(FaixaEtaria.LIVRE)))
    # Assert: episódio com temporada e número iguais não pode duplicar a posição.
    with pytest.raises(RegraDeNegocioError, match="Já existe"):
        # Act: título diferente não muda a identidade natural temporada/número.
        serie.adicionar_episodio(
            Episodio("Outro piloto", 1, 1, Duracao(42), classificacao(FaixaEtaria.LIVRE))
        )
    # Assert: operação rejeitada não altera o estado do agregado.
    assert len(serie.episodios) == 1


def test_serie_rejeita_classificacao_de_episodio_acima_da_serie() -> None:
    # Arrange: série com classificação até 10 anos.
    serie = Serie("Série infantil", classificacao(FaixaEtaria.DEZ))
    episodio_adulto = Episodio("Episódio impróprio", 1, 1, Duracao(40), classificacao(FaixaEtaria.DOZE))
    # Assert: agregado impede inconsistência entre classificação e episódio.
    with pytest.raises(RegraDeNegocioError, match="não pode exceder"):
        # Act: tentativa de inserir mídia fora do limite da série.
        serie.adicionar_episodio(episodio_adulto)
    # Assert: falha preserva coleção original vazia.
    assert serie.episodios == ()


def test_perfil_infantil_bloqueia_classificacao_acima_de_dez() -> None:
    # Arrange: o perfil infantil aplica um teto de classificação de 10 anos.
    infantil = Perfil("Criança", infantil=True)
    livre = Filme("Livre", Duracao(80), classificacao(FaixaEtaria.LIVRE))
    dez_anos = Filme("Dez", Duracao(80), classificacao(FaixaEtaria.DEZ))
    doze_anos = Filme("Doze", Duracao(80), classificacao(FaixaEtaria.DOZE))
    # Assert: livre e 10+ são permitidos, enquanto 12+ fica bloqueado.
    assert infantil.pode_assistir(livre)
    assert infantil.pode_assistir(dez_anos)
    assert not infantil.pode_assistir(doze_anos)


def test_perfil_adulto_nao_bloqueia_por_classificacao_etaria() -> None:
    # Arrange: perfil adulto e mídia com a classificação mais restritiva.
    adulto = Perfil("Adulto")
    filme = Filme("Filme adulto", Duracao(110), classificacao(FaixaEtaria.DEZOITO))
    # Assert: a política infantil não é aplicada a perfis não infantis.
    assert adulto.pode_assistir(filme)


def test_perfil_rejeita_nome_vazio() -> None:
    # Assert: nome não vazio é invariante da entidade Perfil.
    with pytest.raises(ValueError, match="perfil"):
        # Act: espaços não contam como nome.
        Perfil("   ")


def test_usuario_adiciona_ate_cinco_perfis_e_rejeita_o_sexto() -> None:
    # Arrange: cria usuário com e-mail já validado.
    usuario = Usuario("Marco", Email("marco@example.com"))
    # Act: limite permite cinco perfis diferentes.
    for indice in range(1, 6):
        # Cada iteração cria nome único para não disparar a regra de duplicidade.
        usuario.adicionar_perfil(Perfil(f"Perfil {indice}"))
    # Assert: coleção é exposta como tupla e tem exatamente cinco elementos.
    assert len(usuario.perfis) == 5
    # Assert: sexto perfil é recusado e não muda a coleção.
    with pytest.raises(RegraDeNegocioError, match="cinco"):
        # Act: tentar exceder o limite lança erro de negócio.
        usuario.adicionar_perfil(Perfil("Perfil 6"))
    assert len(usuario.perfis) == 5


def test_usuario_rejeita_perfil_duplicado_sem_diferenciar_caixa() -> None:
    # Arrange: cria usuário com um perfil já existente.
    usuario = Usuario("Marco", Email("marco@example.com"))
    usuario.adicionar_perfil(Perfil("Sala"))
    # Assert: nomes repetidos não podem diferir apenas em maiúsculas/minúsculas.
    with pytest.raises(RegraDeNegocioError, match="Já existe"):
        # Act: casefold compara texto sem distinção de caixa.
        usuario.adicionar_perfil(Perfil("sAlA"))


def test_usuario_remove_perfil_por_nome_normalizado() -> None:
    # Arrange: prepara perfil para remoção ignorando caixa e espaços da busca.
    usuario = Usuario("Marco", Email("marco@example.com"))
    usuario.adicionar_perfil(Perfil("Sala"))
    # Act: remove via nome com caixa diferente e espaço externo.
    usuario.remover_perfil("  sALA  ")
    # Assert: remoção ocorreu e a coleção pública continua vazia.
    assert usuario.perfis == ()


def test_usuario_rejeita_remocao_de_perfil_ausente_e_nome_vazio() -> None:
    # Arrange: usuário com e-mail válido e sem perfis cadastrados.
    usuario = Usuario("Marco", Email("marco@example.com"))
    # Assert: nome não encontrado é erro de negócio, não mutação silenciosa.
    with pytest.raises(RegraDeNegocioError, match="Não existe"):
        # Act: busca perfil inexistente.
        usuario.remover_perfil("Ausente")
    # Assert: nome vazio é uma falha de construção da entidade.
    with pytest.raises(ValueError, match="usuário"):
        # Act: usuário sem nome não pode ser criado.
        Usuario("   ", Email("marco@example.com"))

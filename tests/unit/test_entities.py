"""Testes unitários das entidades e regras de domínio."""

from decimal import Decimal
from uuid import uuid4

import pytest

from pyflix.domain.entities.episodio import Episodio
from pyflix.domain.entities.filme import Filme
from pyflix.domain.entities.perfil import Perfil
from pyflix.domain.entities.serie import Serie
from pyflix.domain.entities.tipo_midia import TipoMidia
from pyflix.domain.entities.usuario import Usuario
from pyflix.domain.exceptions import (
    DadoInvalidoError,
    ItemNaoEncontradoError,
    RegraDeNegocioError,
)
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import (
    ClassificacaoIndicativa,
    FaixaEtaria,
)
from pyflix.domain.value_objects.duracao import Duracao
from pyflix.domain.value_objects.email import Email


def classificacao(faixa: FaixaEtaria = FaixaEtaria.LIVRE) -> ClassificacaoIndicativa:
    return ClassificacaoIndicativa(faixa)


def episodio(temporada: int, numero: int, minutos: int = 40) -> Episodio:
    return Episodio(
        f"Episódio {temporada}-{numero}",
        temporada,
        numero,
        Duracao(minutos),
        classificacao(),
    )


def test_filme_normaliza_titulo_e_expoe_estado_somente_para_leitura() -> None:
    filme = Filme(
        "  Exemplo  ",
        Duracao(100),
        classificacao(FaixaEtaria.DEZ),
        Avaliacao(Decimal("9.00")),
    )

    assert filme.titulo == "Exemplo"
    assert filme.tipo is TipoMidia.FILME
    assert filme.duracao.minutos == 100
    assert filme.avaliacao == Avaliacao(Decimal("9.00"))
    with pytest.raises(AttributeError):
        filme.titulo = "Alterado"  # type: ignore[misc]
    with pytest.raises(DadoInvalidoError, match="título"):
        Filme("  ", Duracao(90), classificacao())


def test_episodio_valida_dados_e_nao_e_raiz_do_catalogo() -> None:
    item = episodio(1, 2)

    assert item.temporada == 1
    assert item.numero == 2
    assert item.duracao.minutos == 40
    assert not hasattr(item, "tipo")
    with pytest.raises(DadoInvalidoError, match="temporada"):
        episodio(0, 1)
    with pytest.raises(DadoInvalidoError, match="número"):
        episodio(1, 0)
    with pytest.raises(DadoInvalidoError, match="título"):
        Episodio(" ", 1, 1, Duracao(30), classificacao())


def test_serie_ordena_episodios_e_calcula_duracao_total() -> None:
    serie = Serie("Série", classificacao(FaixaEtaria.DEZ))
    terceiro = episodio(2, 1, 55)
    segundo = episodio(1, 2, 45)
    primeiro = episodio(1, 1, 35)
    serie.adicionar_episodio(terceiro)
    serie.adicionar_episodio(segundo)
    serie.adicionar_episodio(primeiro)

    assert serie.tipo is TipoMidia.SERIE
    assert serie.episodios == (primeiro, segundo, terceiro)
    assert serie.duracao_total_minutos == 135
    assert isinstance(serie.episodios, tuple)


def test_serie_rejeita_posicao_duplicada_sem_alterar_o_agregado() -> None:
    serie = Serie("Série", classificacao(FaixaEtaria.DEZ))
    serie.adicionar_episodio(episodio(1, 1))

    with pytest.raises(RegraDeNegocioError, match="Já existe"):
        serie.adicionar_episodio(episodio(1, 1, 50))

    assert len(serie.episodios) == 1


def test_serie_rejeita_classificacao_acima_da_raiz() -> None:
    serie = Serie("Série", classificacao(FaixaEtaria.DEZ))
    impróprio = Episodio(
        "Impróprio",
        1,
        1,
        Duracao(40),
        classificacao(FaixaEtaria.DOZE),
    )

    with pytest.raises(RegraDeNegocioError, match="não pode exceder"):
        serie.adicionar_episodio(impróprio)

    assert serie.episodios == ()


def test_serie_remove_episodio_por_posicao_e_recalcula_duracao() -> None:
    serie = Serie("Série", classificacao(FaixaEtaria.DEZ))
    serie.adicionar_episodio(episodio(1, 1, 40))
    serie.adicionar_episodio(episodio(1, 2, 50))

    serie.remover_episodio(1, 1)

    assert tuple((item.temporada, item.numero) for item in serie.episodios) == ((1, 2),)
    assert serie.duracao_total_minutos == 50


def test_serie_lanca_erro_ao_remover_episodio_ausente() -> None:
    serie = Serie("Série", classificacao())

    with pytest.raises(ItemNaoEncontradoError, match="Não existe episódio"):
        serie.remover_episodio(1, 1)


def test_serie_rejeita_posicao_invalida_na_remocao() -> None:
    serie = Serie("Série", classificacao())

    with pytest.raises(DadoInvalidoError):
        serie.remover_episodio(0, 1)
    with pytest.raises(DadoInvalidoError):
        serie.remover_episodio(1, True)


def test_entidades_comparam_identidade_por_tipo_concreto_e_uuid() -> None:
    identificador = uuid4()
    primeiro = Filme("Um", Duracao(90), classificacao(), identificador=identificador)
    mesmo = Filme("Outro título", Duracao(120), classificacao(), identificador=identificador)
    serie = Serie("Um", classificacao(), identificador=identificador)

    assert primeiro == mesmo
    assert hash(primeiro) == hash(mesmo)
    assert primeiro != serie
    assert serie != primeiro


def test_usuario_e_perfil_possuem_identidade_e_estado_privado() -> None:
    identificador_usuario = uuid4()
    usuario = Usuario(
        " Marco ",
        Email("marco@example.com"),
        identificador=identificador_usuario,
    )
    mesmo_usuario = Usuario(
        "Outro nome",
        Email("outro@example.com"),
        identificador=identificador_usuario,
    )
    identificador_perfil = uuid4()
    perfil = Perfil("Principal", identificador=identificador_perfil)
    mesmo_perfil = Perfil("Outro", identificador=identificador_perfil)

    assert usuario.nome == "Marco"
    assert usuario == mesmo_usuario
    assert hash(usuario) == hash(mesmo_usuario)
    assert perfil == mesmo_perfil
    assert hash(perfil) == hash(mesmo_perfil)
    with pytest.raises(AttributeError):
        usuario.nome = "Alterado"  # type: ignore[misc]
    with pytest.raises(AttributeError):
        perfil.infantil = True  # type: ignore[misc]


def test_perfil_infantil_bloqueia_classificacao_acima_de_dez() -> None:
    infantil = Perfil("Criança", infantil=True)
    livre = Filme("Livre", Duracao(80), classificacao(FaixaEtaria.LIVRE))
    dez = Filme("Dez", Duracao(80), classificacao(FaixaEtaria.DEZ))
    doze = Filme("Doze", Duracao(80), classificacao(FaixaEtaria.DOZE))

    assert infantil.pode_assistir(livre)
    assert infantil.pode_assistir(dez)
    assert not infantil.pode_assistir(doze)


def test_usuario_respeita_limite_e_unicidade_dos_perfis() -> None:
    usuario = Usuario("Marco", Email("marco@example.com"))
    for indice in range(1, Usuario.LIMITE_PERFIS + 1):
        usuario.adicionar_perfil(Perfil(f"Perfil {indice}"))

    assert len(usuario.perfis) == Usuario.LIMITE_PERFIS
    with pytest.raises(RegraDeNegocioError, match="5 perfis"):
        usuario.adicionar_perfil(Perfil("Perfil adicional"))


def test_usuario_rejeita_nome_de_perfil_duplicado_sem_diferenciar_caixa() -> None:
    usuario = Usuario("Marco", Email("marco@example.com"))
    usuario.adicionar_perfil(Perfil("Sala"))

    with pytest.raises(RegraDeNegocioError, match="Já existe"):
        usuario.adicionar_perfil(Perfil("sAlA"))


def test_usuario_remove_perfil_normalizado_e_rejeita_ausente() -> None:
    usuario = Usuario("Marco", Email("marco@example.com"))
    usuario.adicionar_perfil(Perfil("Sala"))

    usuario.remover_perfil("  sALA  ")

    assert usuario.perfis == ()
    with pytest.raises(RegraDeNegocioError, match="Não existe"):
        usuario.remover_perfil("Ausente")


def test_usuario_rejeita_nome_vazio_com_erro_de_dominio() -> None:
    with pytest.raises(DadoInvalidoError, match="usuário"):
        Usuario(" ", Email("marco@example.com"))

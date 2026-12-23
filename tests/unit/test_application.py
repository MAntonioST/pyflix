"""Testes unitários dos casos de uso e mapeadores do catálogo."""

from decimal import Decimal
from typing import cast
from uuid import UUID, uuid4

import pytest

from pyflix.application.dtos.catalogo import (
    BuscarItemCatalogoInput,
    FilmeDTO,
    RegistroDeMappers,
    RemoverItemCatalogoInput,
    SalvarItemCatalogoInput,
    SerieDTO,
)
from pyflix.application.use_cases.buscar_item_catalogo_por_id import BuscarItemCatalogoPorId
from pyflix.application.use_cases.listar_catalogo import ListarCatalogo
from pyflix.application.use_cases.remover_item_catalogo import RemoverItemCatalogo
from pyflix.application.use_cases.salvar_item_catalogo import SalvarItemCatalogo
from pyflix.domain.entities.episodio import Episodio
from pyflix.domain.entities.filme import Filme
from pyflix.domain.entities.item_catalogo import ItemCatalogo
from pyflix.domain.entities.serie import Serie
from pyflix.domain.exceptions import TipoNaoSuportadoError
from pyflix.domain.repositories.catalogo import GravadorDeCatalogo, LeitorDeCatalogo
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import (
    ClassificacaoIndicativa,
    FaixaEtaria,
)
from pyflix.domain.value_objects.duracao import Duracao
from pyflix.infrastructure.repositories.catalogo_em_memoria import CatalogoEmMemoria


def classificacao(faixa: FaixaEtaria = FaixaEtaria.LIVRE) -> ClassificacaoIndicativa:
    return ClassificacaoIndicativa(faixa)


def filme(titulo: str = "Filme", identificador: UUID | None = None) -> Filme:
    return Filme(
        titulo,
        Duracao(100),
        classificacao(),
        Avaliacao(Decimal("8.50")),
        identificador=identificador,
    )


def test_catalogo_em_memoria_satisfaz_portas_de_leitura_e_escrita() -> None:
    catalogo = CatalogoEmMemoria()
    leitor: LeitorDeCatalogo = catalogo
    gravador: GravadorDeCatalogo = catalogo
    item = filme()

    gravador.salvar(item)

    assert leitor.buscar_por_id(item.identificador) is item
    assert leitor.listar() == [item]


def test_caso_de_uso_salva_e_busca_filme_com_dto_especifico() -> None:
    catalogo = CatalogoEmMemoria()
    item = filme()
    salvar = SalvarItemCatalogo(catalogo)
    buscar = BuscarItemCatalogoPorId(catalogo)

    saida_salvar = salvar.executar(SalvarItemCatalogoInput(item))
    saida_busca = buscar.executar(BuscarItemCatalogoInput(saida_salvar.identificador))

    assert saida_salvar.identificador == item.identificador
    assert isinstance(saida_busca.item, FilmeDTO)
    assert saida_busca.item.titulo == "Filme"
    assert saida_busca.item.duracao_minutos == 100
    assert saida_busca.item.avaliacao == Decimal("8.50")


def test_caso_de_uso_busca_item_ausente_com_none() -> None:
    buscar = BuscarItemCatalogoPorId(CatalogoEmMemoria())

    saida = buscar.executar(BuscarItemCatalogoInput(uuid4()))

    assert saida.item is None


def test_listagem_mapeia_raizes_e_episodios_da_serie() -> None:
    catalogo = CatalogoEmMemoria()
    filme_teste = filme()
    serie = Serie("Série", classificacao(FaixaEtaria.DEZ))
    serie.adicionar_episodio(Episodio("Segundo", 1, 2, Duracao(50), classificacao(FaixaEtaria.DEZ)))
    serie.adicionar_episodio(Episodio("Primeiro", 1, 1, Duracao(40), classificacao(FaixaEtaria.LIVRE)))
    catalogo.salvar(filme_teste)
    catalogo.salvar(serie)

    saida = ListarCatalogo(catalogo).executar()

    assert isinstance(saida.itens[0], FilmeDTO)
    assert isinstance(saida.itens[1], SerieDTO)
    dto_serie = cast(SerieDTO, saida.itens[1])
    assert tuple(item.titulo for item in dto_serie.episodios) == ("Primeiro", "Segundo")
    assert dto_serie.duracao_total_minutos == 90


def test_registro_lanca_erro_quando_tipo_nao_esta_registrado() -> None:
    registro = RegistroDeMappers(mappers={})
    item = cast(ItemCatalogo, filme())

    with pytest.raises(TipoNaoSuportadoError, match="não registrado"):
        registro.mapear(item)


def test_caso_de_uso_remove_item_existente_e_ausente() -> None:
    catalogo = CatalogoEmMemoria()
    item = filme()
    catalogo.salvar(item)
    remover = RemoverItemCatalogo(catalogo)

    primeira = remover.executar(RemoverItemCatalogoInput(item.identificador))
    segunda = remover.executar(RemoverItemCatalogoInput(item.identificador))

    assert primeira.removido is True
    assert segunda.removido is False


def test_catalogo_em_memoria_substitui_item_com_mesmo_uuid() -> None:
    identificador = uuid4()
    catalogo = CatalogoEmMemoria()
    antigo = filme("Antigo", identificador)
    novo = filme("Novo", identificador)

    catalogo.salvar(antigo)
    catalogo.salvar(novo)

    assert catalogo.listar() == [novo]
    assert catalogo.buscar_por_id(identificador) is novo

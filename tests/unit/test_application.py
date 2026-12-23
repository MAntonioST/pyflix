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
from pyflix.application.ports import CatalogoRepository
from pyflix.application.use_cases.buscar_item_catalogo_por_id import BuscarItemCatalogoPorId
from pyflix.application.use_cases.listar_catalogo import ListarCatalogo
from pyflix.application.use_cases.remover_item_catalogo import RemoverItemCatalogo
from pyflix.application.use_cases.salvar_item_catalogo import SalvarItemCatalogo
from pyflix.domain.entities.episodio import Episodio
from pyflix.domain.entities.filme import Filme
from pyflix.domain.entities.item_catalogo import ItemCatalogo
from pyflix.domain.entities.serie import Serie
from pyflix.domain.exceptions import TipoNaoSuportadoError
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import (
    ClassificacaoIndicativa,
    FaixaEtaria,
)
from pyflix.domain.value_objects.duracao import Duracao
from pyflix.infrastructure.repositories.catalogo_em_memoria import CatalogoEmMemoria
from pyflix.infrastructure.unit_of_work import InMemoryUnitOfWork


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


def test_repositorio_em_memoria_satisfaz_porta_de_catalogo() -> None:
    repositorio: CatalogoRepository = CatalogoEmMemoria()
    item = filme()

    repositorio.salvar(item)

    encontrado = repositorio.buscar_por_id(item.identificador)
    assert encontrado == item
    assert repositorio.listar() == [item]


def test_repositorio_em_memoria_isola_entidades_com_copias_profundas() -> None:
    repositorio = CatalogoEmMemoria()
    serie = Serie("Série", classificacao(FaixaEtaria.DEZ))
    repositorio.salvar(serie)
    serie.adicionar_episodio(Episodio("Piloto", 1, 1, Duracao(40), classificacao()))

    encontrada = repositorio.buscar_por_id(serie.identificador)
    assert isinstance(encontrada, Serie)
    assert encontrada.episodios == ()
    encontrada.adicionar_episodio(Episodio("Alterado", 1, 2, Duracao(50), classificacao()))

    listada = repositorio.listar()[0]
    assert isinstance(listada, Serie)
    assert listada.episodios == ()


def test_caso_de_uso_salva_e_busca_filme_com_dto_especifico() -> None:
    uow = InMemoryUnitOfWork()
    item = filme()
    salvar = SalvarItemCatalogo(uow)
    buscar = BuscarItemCatalogoPorId(uow)

    saida_salvar = salvar.executar(SalvarItemCatalogoInput(item))
    saida_busca = buscar.executar(BuscarItemCatalogoInput(saida_salvar.identificador))

    assert saida_salvar.identificador == item.identificador
    assert isinstance(saida_busca.item, FilmeDTO)
    assert saida_busca.item.titulo == "Filme"
    assert saida_busca.item.duracao_minutos == 100
    assert saida_busca.item.avaliacao == Decimal("8.50")


def test_caso_de_uso_busca_item_ausente_com_none() -> None:
    buscar = BuscarItemCatalogoPorId(InMemoryUnitOfWork())

    saida = buscar.executar(BuscarItemCatalogoInput(uuid4()))

    assert saida.item is None


def test_listagem_mapeia_raizes_e_episodios_da_serie() -> None:
    uow = InMemoryUnitOfWork()
    filme_teste = filme()
    serie = Serie("Série", classificacao(FaixaEtaria.DEZ))
    serie.adicionar_episodio(Episodio("Segundo", 1, 2, Duracao(50), classificacao(FaixaEtaria.DEZ)))
    serie.adicionar_episodio(Episodio("Primeiro", 1, 1, Duracao(40), classificacao()))
    with uow as transacao:
        transacao.catalogo.salvar(filme_teste)
        transacao.catalogo.salvar(serie)
        transacao.commit()

    saida = ListarCatalogo(uow).executar()

    assert isinstance(saida.itens[0], FilmeDTO)
    assert isinstance(saida.itens[1], SerieDTO)
    dto_serie = cast(SerieDTO, saida.itens[1])
    assert tuple(item.titulo for item in dto_serie.episodios) == ("Primeiro", "Segundo")
    assert dto_serie.duracao_total_minutos == 90


def test_registro_lanca_erro_quando_tipo_nao_esta_registrado() -> None:
    registro = RegistroDeMappers(mappers={})
    item = cast(ItemCatalogo, object())

    with pytest.raises(TipoNaoSuportadoError, match="não registrado"):
        registro.mapear(item)


def test_caso_de_uso_remove_item_existente_e_ausente() -> None:
    uow = InMemoryUnitOfWork()
    item = filme()
    SalvarItemCatalogo(uow).executar(SalvarItemCatalogoInput(item))
    remover = RemoverItemCatalogo(uow)

    primeira = remover.executar(RemoverItemCatalogoInput(item.identificador))
    segunda = remover.executar(RemoverItemCatalogoInput(item.identificador))

    assert primeira.removido is True
    assert segunda.removido is False


def test_catalogo_em_memoria_atualiza_item_com_mesmo_uuid() -> None:
    identificador = uuid4()
    uow = InMemoryUnitOfWork()
    antigo = filme("Antigo", identificador)
    novo = filme("Novo", identificador)
    salvar = SalvarItemCatalogo(uow)

    salvar.executar(SalvarItemCatalogoInput(antigo))
    salvar.executar(SalvarItemCatalogoInput(novo))

    encontrado = BuscarItemCatalogoPorId(uow).executar(BuscarItemCatalogoInput(identificador))
    assert isinstance(encontrado.item, FilmeDTO)
    assert encontrado.item.titulo == "Novo"

"""Testes da unidade de trabalho e da confirmação transacional em memória."""

from decimal import Decimal

import pytest

from pyflix.application.ports import UnitOfWork
from pyflix.domain.entities.filme import Filme
from pyflix.domain.value_objects.avaliacao import Avaliacao
from pyflix.domain.value_objects.classificacao_indicativa import ClassificacaoIndicativa, FaixaEtaria
from pyflix.domain.value_objects.duracao import Duracao
from pyflix.infrastructure.unit_of_work import InMemoryUnitOfWork


def filme(titulo: str = "Filme") -> Filme:
    return Filme(
        titulo,
        Duracao(90),
        ClassificacaoIndicativa(FaixaEtaria.LIVRE),
        Avaliacao(Decimal("8.0")),
    )


def test_unidade_de_trabalho_satisfaz_porta_da_aplicacao() -> None:
    uow: UnitOfWork = InMemoryUnitOfWork()

    assert uow.catalogo.listar() == []


def test_unidade_de_trabalho_persiste_alteracoes_confirmadas() -> None:
    uow = InMemoryUnitOfWork()
    item = filme()

    with uow as transacao:
        transacao.catalogo.salvar(item)
        transacao.commit()

    encontrado = uow.catalogo.buscar_por_id(item.identificador)
    assert encontrado == item


def test_unidade_de_trabalho_reverte_alteracoes_sem_commit() -> None:
    uow = InMemoryUnitOfWork()
    item = filme()

    with uow as transacao:
        transacao.catalogo.salvar(item)

    assert uow.catalogo.buscar_por_id(item.identificador) is None


def test_unidade_de_trabalho_reverte_alteracoes_quando_ocorre_excecao() -> None:
    uow = InMemoryUnitOfWork()
    item = filme()

    with pytest.raises(RuntimeError, match="falha simulada"):
        with uow as transacao:
            transacao.catalogo.salvar(item)
            transacao.commit()
            raise RuntimeError("falha simulada")

    assert uow.catalogo.buscar_por_id(item.identificador) is None


def test_commit_exige_uma_transacao_ativa() -> None:
    uow = InMemoryUnitOfWork()

    with pytest.raises(RuntimeError, match="Não há transação"):
        uow.commit()


def test_rollback_preserva_estado_confirmado_anterior() -> None:
    uow = InMemoryUnitOfWork()
    persistido = filme("Persistido")
    descartado = filme("Descartado")
    with uow as transacao:
        transacao.catalogo.salvar(persistido)
        transacao.commit()

    with uow as transacao:
        transacao.catalogo.salvar(descartado)

    assert uow.catalogo.buscar_por_id(persistido.identificador) == persistido
    assert uow.catalogo.buscar_por_id(descartado.identificador) is None


def test_repositorio_nao_altera_estado_ao_receber_ou_devolver_entidade() -> None:
    uow = InMemoryUnitOfWork()
    item = filme()
    with uow as transacao:
        transacao.catalogo.salvar(item)
        transacao.commit()

    item._titulo = "Mutado externamente"
    obtido = uow.catalogo.buscar_por_id(item.identificador)
    assert obtido is not None
    obtido._titulo = "Mutado na leitura"

    confirmado = uow.catalogo.buscar_por_id(item.identificador)
    assert confirmado is not None
    assert confirmado.titulo == "Filme"

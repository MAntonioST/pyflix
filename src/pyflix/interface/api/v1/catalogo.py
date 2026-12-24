"""Rotas HTTP para criar, consultar e remover itens do catálogo."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status

from pyflix.application.dtos.catalogo import (
    BuscarItemCatalogoInput,
    EpisodioInput,
    ItemCatalogoDTO,
    RemoverItemCatalogoInput,
    SalvarFilmeInput,
    SalvarSerieInput,
)
from pyflix.application.use_cases.buscar_item_catalogo_por_id import BuscarItemCatalogoPorId
from pyflix.application.use_cases.listar_catalogo import ListarCatalogo
from pyflix.application.use_cases.remover_item_catalogo import RemoverItemCatalogo
from pyflix.application.use_cases.salvar_item_catalogo import SalvarItemCatalogo
from pyflix.domain.entities.tipo_midia import TipoMidia
from pyflix.infrastructure.sqlalchemy_unit_of_work import SqlAlchemyUnitOfWork
from pyflix.interface.api.v1.dependencies import get_unit_of_work
from pyflix.interface.api.v1.schemas import (
    CatalogoResponse,
    FilmeCreate,
    FilmeResponse,
    SerieCreate,
    SerieResponse,
)

router = APIRouter(prefix="/api/v1", tags=["Catálogo"])
UnidadeDeTrabalho = Annotated[SqlAlchemyUnitOfWork, Depends(get_unit_of_work)]


@router.post(
    "/catalogo/filmes",
    response_model=FilmeResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_filme(payload: FilmeCreate, uow: UnidadeDeTrabalho) -> FilmeResponse:
    """Cadastra um filme e retorna a representação persistida."""
    salvo = SalvarItemCatalogo(uow).executar(
        SalvarFilmeInput(
            titulo=payload.titulo,
            duracao_minutos=payload.duracao_minutos,
            classificacao_idade_minima=payload.classificacao_idade_minima,
            avaliacao=payload.avaliacao,
        )
    )
    resultado = BuscarItemCatalogoPorId(uow).executar(BuscarItemCatalogoInput(salvo.identificador))
    if resultado.item is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Falha ao ler o filme salvo.",
        )
    return FilmeResponse.model_validate(resultado.item)


@router.post(
    "/catalogo/series",
    response_model=SerieResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_serie(payload: SerieCreate, uow: UnidadeDeTrabalho) -> SerieResponse:
    """Cadastra uma série e os episódios como um único agregado."""
    entrada = SalvarSerieInput(
        titulo=payload.titulo,
        classificacao_idade_minima=payload.classificacao_idade_minima,
        episodios=tuple(
            EpisodioInput(
                titulo=episodio.titulo,
                temporada=episodio.temporada,
                numero=episodio.numero,
                duracao_minutos=episodio.duracao_minutos,
                classificacao_idade_minima=episodio.classificacao_idade_minima,
            )
            for episodio in payload.episodios
        ),
    )
    salvo = SalvarItemCatalogo(uow).executar(entrada)
    resultado = BuscarItemCatalogoPorId(uow).executar(BuscarItemCatalogoInput(salvo.identificador))
    if resultado.item is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Falha ao ler a série salva.",
        )
    return SerieResponse.model_validate(resultado.item)


def _mapear_resposta(item: ItemCatalogoDTO) -> CatalogoResponse:
    """Converte o DTO de aplicação para o schema público correspondente."""
    if item.tipo is TipoMidia.FILME:
        return FilmeResponse.model_validate(item)
    return SerieResponse.model_validate(item)


@router.get("/catalogo", response_model=list[CatalogoResponse])
def listar_catalogo(uow: UnidadeDeTrabalho) -> list[CatalogoResponse]:
    """Lista filmes e séries persistidos no catálogo."""
    return [_mapear_resposta(item) for item in ListarCatalogo(uow).executar().itens]


@router.get("/catalogo/{identificador}", response_model=CatalogoResponse)
def buscar_item(identificador: UUID, uow: UnidadeDeTrabalho) -> CatalogoResponse:
    """Busca uma raiz do catálogo pelo UUID."""
    resultado = BuscarItemCatalogoPorId(uow).executar(BuscarItemCatalogoInput(identificador))
    if resultado.item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item não encontrado.")
    return _mapear_resposta(resultado.item)


@router.delete("/catalogo/{identificador}", status_code=status.HTTP_204_NO_CONTENT)
def remover_item(identificador: UUID, uow: UnidadeDeTrabalho) -> Response:
    """Remove um item ou responde 404 quando ele não existe."""
    resultado = RemoverItemCatalogo(uow).executar(RemoverItemCatalogoInput(identificador))
    if not resultado.removido:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item não encontrado.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)

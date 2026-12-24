"""Rotas que adaptam as respostas da API principal para a interface."""

from typing import cast

import httpx
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/api/v1", tags=["Interface"])


def _client(request: Request) -> httpx.AsyncClient:
    """Obtém o cliente HTTP compartilhado durante o ciclo de vida da aplicação."""
    return cast(httpx.AsyncClient, request.app.state.api_client)


async def _request_api(
    request: Request,
    method: str,
    path: str,
    payload: dict[str, object] | None = None,
) -> httpx.Response:
    """Executa uma chamada à API principal e converte falhas de conexão em 502."""
    try:
        return await _client(request).request(method, path, json=payload)
    except httpx.RequestError as error:
        raise HTTPException(
            status_code=502,
            detail="Não foi possível conectar à API principal do PyFlix.",
        ) from error


def _response(upstream: httpx.Response) -> Response:
    """Encaminha o corpo e o status da resposta da API principal."""
    headers = {}
    content_type = upstream.headers.get("content-type")
    if content_type:
        headers["content-type"] = content_type
    return Response(content=upstream.content, status_code=upstream.status_code, headers=headers)


@router.get("/home")
async def get_home(request: Request) -> Response:
    """Compõe itens e totais do catálogo para a tela inicial."""
    upstream = await _request_api(request, "GET", "catalogo")
    if upstream.is_error:
        return _response(upstream)

    items = upstream.json()
    if not isinstance(items, list):
        raise HTTPException(status_code=502, detail="A API principal retornou um catálogo inválido.")

    films = sum(isinstance(item, dict) and item.get("tipo") == "FILME" for item in items)
    series = sum(isinstance(item, dict) and item.get("tipo") == "SERIE" for item in items)
    return JSONResponse(content={"total": len(items), "filmes": films, "series": series, "catalogo": items})


@router.get("/catalogo")
async def list_catalog(request: Request) -> Response:
    """Encaminha a listagem do catálogo à API principal."""
    return _response(await _request_api(request, "GET", "catalogo"))


@router.get("/catalogo/{identificador}")
async def get_catalog_item(request: Request, identificador: str) -> Response:
    """Encaminha a busca de um item à API principal."""
    return _response(await _request_api(request, "GET", f"catalogo/{identificador}"))


@router.post("/catalogo/filmes")
async def create_film(request: Request, payload: dict[str, object]) -> Response:
    """Encaminha o cadastro de filme à API principal."""
    return _response(await _request_api(request, "POST", "catalogo/filmes", payload))


@router.post("/catalogo/series")
async def create_series(request: Request, payload: dict[str, object]) -> Response:
    """Encaminha o cadastro de série à API principal."""
    return _response(await _request_api(request, "POST", "catalogo/series", payload))


@router.delete("/catalogo/{identificador}")
async def delete_catalog_item(request: Request, identificador: str) -> Response:
    """Encaminha a remoção de um item à API principal."""
    return _response(await _request_api(request, "DELETE", f"catalogo/{identificador}"))

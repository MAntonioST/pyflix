"""Testes das rotas e da composição do BFF."""

import asyncio
import json

import httpx
from fastapi import FastAPI
from pyflix_bff.config import Settings
from pyflix_bff.main import create_app


async def _request_app(
    app: FastAPI,
    method: str,
    path: str,
    payload: dict[str, object] | None = None,
) -> httpx.Response:
    """Executa uma requisição de teste dentro do ciclo de vida da aplicação."""
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://testserver",
        ) as client:
            return await client.request(method, path, json=payload)


def test_home_composes_catalog_counts() -> None:
    """A home agrega catálogo e totais por tipo em uma única resposta."""
    items = [
        {"identificador": "1", "titulo": "Filme A", "tipo": "FILME"},
        {"identificador": "2", "titulo": "Série A", "tipo": "SERIE"},
        {"identificador": "3", "titulo": "Filme B", "tipo": "FILME"},
    ]

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path == "/api/v1/catalogo"
        return httpx.Response(200, json=items)

    app = create_app(Settings(api_url="http://catalog.test/api/v1"), httpx.MockTransport(handler))
    response = asyncio.run(_request_app(app, "GET", "/api/v1/home"))

    assert response.status_code == 200
    assert response.json() == {"total": 3, "filmes": 2, "series": 1, "catalogo": items}


def test_create_film_forwards_payload_and_response() -> None:
    """O cadastro encaminha o corpo sem alterar o contrato da API principal."""
    expected_payload = {
        "titulo": "O Viajante",
        "duracao_minutos": 118,
        "classificacao_idade_minima": 12,
        "avaliacao": 8.25,
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path == "/api/v1/catalogo/filmes"
        assert json.loads(request.content) == expected_payload
        return httpx.Response(201, json={"identificador": "abc", **expected_payload})

    app = create_app(Settings(api_url="http://catalog.test/api/v1"), httpx.MockTransport(handler))
    response = asyncio.run(_request_app(app, "POST", "/api/v1/catalogo/filmes", expected_payload))

    assert response.status_code == 201
    assert response.json()["titulo"] == expected_payload["titulo"]


def test_api_unavailable_returns_bad_gateway() -> None:
    """Uma falha de conexão com o backend é representada como HTTP 502."""

    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("offline", request=request)

    app = create_app(Settings(api_url="http://catalog.test/api/v1"), httpx.MockTransport(handler))
    response = asyncio.run(_request_app(app, "GET", "/api/v1/catalogo"))

    assert response.status_code == 502
    assert response.json()["detail"] == "Não foi possível conectar à API principal do PyFlix."

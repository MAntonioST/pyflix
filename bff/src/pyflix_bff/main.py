"""Aplicação HTTP do Backend for Frontend PyFlix."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from pyflix_bff.config import Settings
from pyflix_bff.routes import router


def create_app(
    settings: Settings | None = None,
    transport: httpx.AsyncBaseTransport | None = None,
) -> FastAPI:
    """Cria o BFF com cliente HTTP configurável para a API principal."""
    configuration = settings or Settings.from_environment()
    base_url = f"{configuration.api_url}/"

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        async with httpx.AsyncClient(base_url=base_url, transport=transport, timeout=10.0) as client:
            app.state.api_client = client
            yield

    app = FastAPI(
        title="PyFlix BFF",
        description="Backend for Frontend que adapta e compõe dados para a interface Angular.",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.include_router(router)

    @app.get("/health", tags=["Sistema"])
    async def health() -> dict[str, str]:
        """Informa se o BFF está respondendo."""
        return {"status": "ok"}

    return app


app = create_app()

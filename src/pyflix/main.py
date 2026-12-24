"""Ponto de composição e inicialização da API PyFlix."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from pyflix.config import Settings, get_settings
from pyflix.domain.exceptions import (
    DadoInvalidoError,
    ErroDeDominio,
    ItemNaoEncontradoError,
    RegraDeNegocioError,
    TipoNaoSuportadoError,
)
from pyflix.infrastructure.database.session import create_database_engine, create_session_factory
from pyflix.interface.api.v1.catalogo import router as catalogo_router


def create_app(settings: Settings | None = None) -> FastAPI:
    """Monta a API e seus adaptadores de persistência."""
    configuracoes = settings if settings is not None else get_settings()
    engine = create_database_engine(configuracoes.database_url, echo=configuracoes.sql_echo)
    session_factory = create_session_factory(engine)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        yield
        engine.dispose()

    app = FastAPI(
        title="PyFlix API",
        description="API experimental para cadastro e consulta do catálogo PyFlix.",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.include_router(catalogo_router)

    @app.get("/health", tags=["Sistema"])
    def health() -> dict[str, str]:
        """Informa se o processo HTTP está respondendo."""
        return {"status": "ok"}

    @app.exception_handler(DadoInvalidoError)
    async def dado_invalido(_request: Request, erro: DadoInvalidoError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(erro)})

    @app.exception_handler(RegraDeNegocioError)
    async def regra_de_negocio(_request: Request, erro: RegraDeNegocioError) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(erro)})

    @app.exception_handler(ItemNaoEncontradoError)
    async def item_nao_encontrado(_request: Request, erro: ItemNaoEncontradoError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(erro)})

    @app.exception_handler(TipoNaoSuportadoError)
    async def tipo_nao_suportado(_request: Request, erro: TipoNaoSuportadoError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(erro)})

    @app.exception_handler(ErroDeDominio)
    async def erro_de_dominio(_request: Request, erro: ErroDeDominio) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(erro)})

    return app


app = create_app()

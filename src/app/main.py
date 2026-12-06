import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import Response

from app.config import settings
from app.constantes import (
    CAMINHO_DOCS,
    CAMINHO_HEALTH,
    CAMINHO_OPENAPI,
    CAMINHOS_PUBLICOS,
    NOME_HEADER_API_KEY,
)
from app.db import open_pool
from app.erros import instalar_tratamento_erros
from app.rotas import auxiliares, leciona, professores, turmas, usuarios
from app.seguranca import validar_api_key


def _resposta_corpo_excedido(request: Request, limite: int) -> JSONResponse | None:
    tamanho = request.headers.get("content-length")
    if tamanho and int(tamanho) > limite:
        return JSONResponse(status_code=413, content={"detail": "Corpo da requisição excede o limite"})
    return None


async def _resposta_corpo_grande(request: Request, limite: int) -> JSONResponse | None:
    resposta = _resposta_corpo_excedido(request, limite)
    if resposta is not None:
        return resposta
    if len(await request.body()) > limite:
        return JSONResponse(status_code=413, content={"detail": "Corpo da requisição excede o limite"})
    return None


def _resposta_acesso_negado(request: Request) -> JSONResponse | None:
    if request.url.path in CAMINHOS_PUBLICOS:
        return None
    try:
        validar_api_key(request.headers.get(NOME_HEADER_API_KEY, ""), settings.api_key)
    except HTTPException as erro:
        return JSONResponse(
            status_code=erro.status_code,
            content={"detail": erro.detail},
            headers=erro.headers,
        )
    request.state.api_key_validada = True
    return None


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    app.state.pool = open_pool()
    try:
        yield
    finally:
        app.state.pool.close()


async def limitar_corpo(request: Request, call_next: RequestResponseEndpoint) -> Response:
    resposta = await _resposta_corpo_grande(request, settings.max_body_bytes)
    if resposta is not None:
        return resposta
    resposta = _resposta_acesso_negado(request)
    if resposta is not None:
        return resposta
    return await call_next(request)


def _instalar_rotas(app: FastAPI) -> None:
    @app.get(CAMINHO_HEALTH, include_in_schema=False)
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    for router in (usuarios.router, professores.router, turmas.router, leciona.router, auxiliares.router):
        app.include_router(router)


def criar_app() -> FastAPI:
    app = FastAPI(
        title="CRUD Universidade",
        version="1.0.0",
        docs_url=CAMINHO_DOCS if settings.docs_ativo else None,
        redoc_url=None,
        openapi_url=CAMINHO_OPENAPI if settings.docs_ativo else None,
        lifespan=lifespan,
    )
    instalar_tratamento_erros(app)
    app.middleware("http")(limitar_corpo)
    _instalar_rotas(app)
    return app


app = criar_app()

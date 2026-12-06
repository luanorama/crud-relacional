import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.config import settings
from app.db import open_pool
from app.erros import instalar_tratamento_erros
from app.rotas import auxiliares, leciona, professores, turmas, usuarios
from app.seguranca import exigir_api_key

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.pool = open_pool()
    try:
        yield
    finally:
        app.state.pool.close()


app = FastAPI(
    title="CRUD Universidade",
    version="1.0.0",
    docs_url="/docs" if settings.docs_ativo else None,
    redoc_url=None,
    openapi_url="/openapi.json" if settings.docs_ativo else None,
    lifespan=lifespan,
)
instalar_tratamento_erros(app)


@app.exception_handler(RequestValidationError)
async def erro_validacao(_: Request, exc: RequestValidationError):
    # Nunca ecoa `input`/`ctx` do Pydantic: podem conter senha ou dados enviados.
    mensagens = {
        "missing": "Campo obrigatório",
        "string_too_long": "Texto excede o tamanho permitido",
        "string_too_short": "Texto abaixo do tamanho mínimo",
        "string_pattern_mismatch": "Formato de texto inválido",
        "literal_error": "Valor não permitido",
        "int_parsing": "Número inteiro inválido",
        "int_type": "Número inteiro esperado",
        "value_error": "Valor inválido",
    }
    itens = [{"loc": list(e.get("loc", ())), "msg": mensagens.get(e.get("type"), "Valor inválido"), "type": e.get("type", "value_error")} for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": "Requisição inválida", "errors": itens})


@app.middleware("http")
async def limitar_corpo(request: Request, call_next):
    tamanho = request.headers.get("content-length")
    if tamanho and int(tamanho) > settings.max_body_bytes:
        return JSONResponse(status_code=413, content={"detail": "Corpo da requisição excede o limite"})
    corpo = await request.body()
    if len(corpo) > settings.max_body_bytes:
        return JSONResponse(status_code=413, content={"detail": "Corpo da requisição excede o limite"})
    if request.url.path not in {"/healthz", "/docs", "/openapi.json"} and not settings.api_key:
        return JSONResponse(status_code=503, content={"detail": "API não configurada"})
    if request.url.path not in {"/healthz", "/docs", "/openapi.json"}:
        from secrets import compare_digest
        supplied = request.headers.get("X-API-Key", "")
        if not supplied or not compare_digest(supplied, settings.api_key):
            return JSONResponse(status_code=401, content={"detail": "Chave de API ausente ou inválida"}, headers={"WWW-Authenticate": "ApiKey"})
    return await call_next(request)


@app.get("/healthz", include_in_schema=False)
def healthz():
    return {"status": "ok"}


for router in (usuarios.router, professores.router, turmas.router, leciona.router, auxiliares.router):
    app.include_router(router)

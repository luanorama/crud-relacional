import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from psycopg import Error as PsycopgError

logger = logging.getLogger("app.erros")

_MENSAGENS = {
    "23505": (409, "Registro já existe ou viola uma regra de unicidade"),
    "23503": (409, "A operação conflita com um registro relacionado"),
    "23502": (422, "Campo obrigatório ausente"),
    "23514": (422, "Valor fora das regras permitidas"),
    "22P02": (422, "Valor inválido para o tipo do campo"),
    "22001": (422, "Texto excede o tamanho permitido"),
    "22003": (422, "Número fora da faixa permitida"),
    "22007": (422, "Data inválida"),
    "22008": (422, "Data fora da faixa permitida"),
}


def instalar_tratamento_erros(app: FastAPI) -> None:
    @app.exception_handler(PsycopgError)
    async def erro_banco(_: Request, exc: PsycopgError) -> JSONResponse:
        state = getattr(exc, "sqlstate", None)
        status, mensagem = _MENSAGENS.get(state, (500, "Erro interno ao processar a operação"))
        constraint = getattr(getattr(exc, "diag", None), "constraint_name", None) if status != 500 else None
        if status == 500:
            logger.exception("Falha PostgreSQL não classificada", exc_info=exc)
        return JSONResponse(status_code=status, content={"detail": mensagem, "constraint": constraint})

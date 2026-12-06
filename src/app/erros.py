import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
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

_MENSAGENS_VALIDACAO = {
    "missing": "Campo obrigatório",
    "string_too_long": "Texto excede o tamanho permitido",
    "string_too_short": "Texto abaixo do tamanho mínimo",
    "string_pattern_mismatch": "Formato de texto inválido",
    "literal_error": "Valor não permitido",
    "int_parsing": "Número inteiro inválido",
    "int_type": "Número inteiro esperado",
    "value_error": "Valor inválido",
}


def _mensagem_validacao(tipo: str) -> str:
    return _MENSAGENS_VALIDACAO.get(tipo, "Valor inválido")


def _item_erro_validacao(erro: dict) -> dict:
    tipo = erro.get("type", "value_error")
    return {
        "loc": list(erro.get("loc", ())),
        "msg": _mensagem_validacao(tipo),
        "type": tipo,
    }


async def erro_validacao(_: Request, exc: RequestValidationError) -> JSONResponse:
    itens = [_item_erro_validacao(erro) for erro in exc.errors()]
    return JSONResponse(
        status_code=422,
        content={"detail": "Requisição inválida", "errors": itens},
    )


async def erro_banco(_: Request, exc: PsycopgError) -> JSONResponse:
    state = getattr(exc, "sqlstate", None)
    status, mensagem = _MENSAGENS.get(state, (500, "Erro interno ao processar a operação"))
    constraint = getattr(getattr(exc, "diag", None), "constraint_name", None) if status != 500 else None
    if status == 500:
        logger.exception("Falha PostgreSQL não classificada", exc_info=exc)
    return JSONResponse(status_code=status, content={"detail": mensagem, "constraint": constraint})


def instalar_tratamento_erros(app: FastAPI) -> None:
    app.add_exception_handler(PsycopgError, erro_banco)
    app.add_exception_handler(RequestValidationError, erro_validacao)

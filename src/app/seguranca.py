import secrets

from fastapi import Depends, HTTPException, Request
from fastapi.security import APIKeyHeader

from app.config import settings
from app.constantes import NOME_HEADER_API_KEY


api_key_header = APIKeyHeader(name=NOME_HEADER_API_KEY, auto_error=False)


def validar_api_key(chave: str | None, chave_configurada: str) -> None:
    if not chave_configurada:
        raise HTTPException(503, "API não configurada")
    if not chave or not secrets.compare_digest(chave, chave_configurada):
        raise HTTPException(status_code=401, detail="Chave de API ausente ou inválida", headers={"WWW-Authenticate": "ApiKey"})


def exigir_api_key(
    request: Request,
    x_api_key: str | None = Depends(api_key_header),
) -> None:
    if getattr(request.state, "api_key_validada", False):
        return
    validar_api_key(x_api_key, settings.api_key)

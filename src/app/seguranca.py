import secrets

from fastapi import Depends, HTTPException
from fastapi.security import APIKeyHeader

from app.config import settings


api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def exigir_api_key(x_api_key: str | None = Depends(api_key_header)) -> None:
    if not x_api_key or not secrets.compare_digest(x_api_key, settings.api_key):
        raise HTTPException(status_code=401, detail="Chave de API ausente ou inválida", headers={"WWW-Authenticate": "ApiKey"})
